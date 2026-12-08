import contextlib
import io
import json
import os
import re
import unittest
from html import unescape
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from scripts import build_readme, sync

PROMPT = (
    "A cinematic 35mm portrait of a street musician tuning an acoustic guitar under warm neon rain "
    "in a narrow Tokyo alley, shallow depth of field, subtle film grain."
)
PHOTO = "https://pbs.twimg.com/media/SAMPLEPHOTO123.jpg?name=orig"


def candidate(post_id="42", title="Street Musician in Neon Rain", category="portrait", prompt=PROMPT, mode="", model="Nano Banana 2.1"):
    return sync.Candidate(
        f"https://x.com/Artist/status/{post_id}",
        "Artist",
        title,
        category,
        prompt,
        mode=mode,
        model=model,
    )


def source_rows(rows):
    return rows


def verified(creator="Artist", text=None, reply_texts=(), photos=None):
    return {
        "status": "found",
        "creator": creator,
        "language": "en",
        "text": PROMPT if text is None else text,
        "reply_texts": list(reply_texts),
        "prompt": "",
        "likes": 19,
        "photos": [{"url": PHOTO, "width": 1024, "height": 1280}] if photos is None else photos,
    }


class SyncTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory(dir=Path(__file__).parent)
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.output = io.StringIO()
        self.enterContext(contextlib.redirect_stdout(self.output))

    def run_sync(self, *sources):
        return sync.sync(self.root, [(url, "json", source_rows) for url in sources], live_sources=())

    def entries(self):
        return json.loads((self.root / "data/prompts.json").read_bytes())

    @patch.object(sync, "download_preview", return_value=b"\xff\xd8preview\xff\xd9")
    @patch.object(sync, "verify_post", return_value=verified())
    @patch.object(sync, "read_json")
    def test_dedupes_post_ids_and_skips_failed_source(self, read, verify, download):
        read.side_effect = [OSError("unavailable"), [candidate(), candidate(title="Alternate title")]]
        self.assertEqual(self.run_sync("unavailable-url", "working-url"), 0)
        verify.assert_called_once_with("42", ())
        download.assert_called_once_with(PHOTO)
        self.assertEqual([entry["id"] for entry in self.entries()], ["x-42"])
        self.assertEqual((self.root / "data/prompts/x-42.txt").read_text(), PROMPT)
        self.assertIn("Source skipped unavailable-url", self.output.getvalue())

    @patch.object(sync, "download_preview", return_value=b"\xff\xd8preview\xff\xd9")
    @patch.object(sync, "verify_post", return_value=verified())
    @patch.object(sync, "read_json")
    def test_published_ids_and_entries_survive_refresh(self, read, verify, download):
        read.return_value = [candidate()]
        self.assertEqual(self.run_sync("working-url"), 0)
        path = self.root / "data/prompts.json"
        original = path.read_bytes(), path.stat().st_mtime_ns
        read.return_value = [candidate(title="Renamed upstream")]
        self.assertEqual(self.run_sync("working-url"), 0)
        read.return_value = []
        self.assertEqual(self.run_sync("working-url"), 0)
        self.assertEqual((path.read_bytes(), path.stat().st_mtime_ns), original)
        verify.assert_called_once_with("42", ())
        download.assert_called_once_with(PHOTO)

    @patch.object(sync, "read_json", side_effect=OSError("unavailable"))
    def test_all_sources_failing_keeps_files_untouched(self, read):
        path = self.root / "data/prompts.json"
        path.parent.mkdir()
        path.write_text("[]\n")
        original = path.read_bytes(), path.stat().st_mtime_ns
        self.assertEqual(self.run_sync("unavailable-url"), 1)
        self.assertEqual((path.read_bytes(), path.stat().st_mtime_ns), original)
        self.assertFalse((path.parent / "verification.json").exists())

    @patch.object(sync, "download_preview")
    @patch.object(sync, "verify_post", return_value=verified("SomebodyElse"))
    @patch.object(sync, "read_json", return_value=[candidate()])
    def test_wrong_author_is_not_published_and_is_cached(self, read, verify, download):
        self.assertEqual(self.run_sync("working-url"), 0)
        self.assertEqual(self.run_sync("working-url"), 0)
        self.assertEqual(self.entries(), [])
        verify.assert_called_once_with("42", ())
        download.assert_not_called()
        self.assertIn("author mismatch: 1", self.output.getvalue())

    def test_prompt_must_match_verified_post_or_reply(self):
        mismatched = verified(text="Completely unrelated caption with no prompt text at all.")
        self.assertEqual(
            sync.choose_entry("42", [candidate()], mismatched, {}, "2026-12-08"),
            ("prompt does not match post", None),
        )
        in_reply = verified(text="Here is my latest test image!", reply_texts=[f"Prompt:\n{PROMPT}"])
        status, entry = sync.choose_entry("42", [candidate()], in_reply, {}, "2026-12-08")
        self.assertEqual(status, "ready")
        self.assertEqual(entry["id"], "x-42")

    @patch.object(sync, "download_preview")
    @patch.object(sync, "verify_post")
    @patch.object(sync, "read_json")
    def test_prompt_with_web_link_or_tool_ad_is_not_added(self, read, verify, download):
        link_prompt = PROMPT + "\n\nTry it here: https://platform.example.ai/r/abc123"
        verify.return_value = verified(text=link_prompt)
        read.return_value = [candidate(prompt=link_prompt)]
        self.assertEqual(self.run_sync("working-url"), 0)
        self.assertEqual(self.entries(), [])
        self.assertFalse((self.root / "data/prompts/x-42.txt").exists())
        download.assert_not_called()
        self.assertIn("prompt contains web link: 1", self.output.getvalue())

        www_prompt = PROMPT + " Visit www.example.com for more."
        self.assertEqual(
            sync.choose_entry("43", [candidate("43", prompt=www_prompt)], verified(text=www_prompt), {}, "2026-12-08"),
            ("prompt contains web link", None),
        )

        bare_domain = PROMPT + " Made on toolsite.ai today."
        self.assertEqual(
            sync.choose_entry("44", [candidate("44", prompt=bare_domain)], verified(text=bare_domain), {}, "2026-12-08"),
            ("prompt contains web link", None),
        )

        ad_prompt = PROMPT + " Use promo code SAVE20 for a free trial."
        self.assertEqual(
            sync.choose_entry("45", [candidate("45", prompt=ad_prompt)], verified(text=ad_prompt), {}, "2026-12-08"),
            ("prompt contains tool ad", None),
        )

        handle_ad = "Made with Nano Banana 2 on @OtherToolAI\n" + PROMPT
        self.assertEqual(
            sync.choose_entry("45", [candidate("45", prompt=handle_ad)], verified(text=handle_ad), {}, "2026-12-08"),
            ("prompt contains tool ad", None),
        )

        clean_prompt = PROMPT + " Rendered in Three.js using reference.png."
        status, entry = sync.choose_entry("46", [candidate("46", prompt=clean_prompt)], verified(text=clean_prompt), {}, "2026-12-08")
        self.assertEqual(status, "ready")
        self.assertEqual(entry["id"], "x-46")

    def test_caption_requires_full_prompt(self):
        caption = "I tested a new image model.\n\nPrompt → blue lighting."
        self.assertEqual(sync.prompt_from_caption(caption), "")
        self.assertEqual(sync.prompt_from_caption("Prompt 👇\n\n" + PROMPT + "\nhttps://t.co/img123"), PROMPT)

    def test_detect_model_labels_each_nano_banana_release(self):
        self.assertEqual(sync.detect_model([], ["Tested this on Neon Banana 3 today!"]), "Nano Banana 3")
        self.assertEqual(sync.detect_model([], ["New Nano Banana 3 transparent PNG test"]), "Nano Banana 3")
        self.assertEqual(
            sync.detect_model([candidate(model="Nano Banana Pro")], ["Gemini Nano Banana 3.0 prompt"], "1996559154240967144"),
            "Nano Banana Pro",
        )
        self.assertEqual(sync.detect_model([], ["Made with Nano Banana 2.1"]), "Nano Banana 2.1")
        self.assertEqual(sync.detect_model([], ["Made with Nano Banana 2"]), "Nano Banana 2")
        self.assertEqual(sync.detect_model([], ["Made with Nano Banana Pro"]), "Nano Banana Pro")
        self.assertEqual(sync.detect_model([candidate(model="Nano Banana 2.1")], ["Just a clean prompt"]), "Nano Banana 2.1")

    def test_mode_distinguishes_t2i_and_edit(self):
        self.assertEqual(sync.prompt_mode([candidate()], PROMPT), "t2i")
        edit_prompt = "Restore this photo, keep the exact face from the uploaded portrait, and replace the background with a misty pine forest."
        self.assertEqual(sync.prompt_mode([candidate(prompt=edit_prompt)], edit_prompt), "edit")
        self.assertEqual(sync.prompt_mode([candidate(mode="edit")], PROMPT), "edit")
        self.assertEqual(sync.prompt_mode([candidate(category="image-editing")], PROMPT), "edit")

    def test_x_api_skips_when_bearer_token_missing(self):
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("X_BEARER_TOKEN", None)
            with patch.object(sync, "read_json") as read:
                self.assertIsNone(sync.discover_x_api())
                read.assert_not_called()

    def test_every_readme_links_each_entry_with_prompt_id_and_page_url(self):
        _, entry = sync.choose_entry("42", [candidate()], verified(), {}, "2026-12-08")
        pattern = re.escape(build_readme.PAGE_URL) + r"[^\s\"\)]+"
        for path, readme in build_readme.render_all([entry]).items():
            with self.subTest(path=path):
                urls = re.findall(pattern, readme)
                self.assertEqual(len(urls), 4)
                queries = [parse_qs(urlsplit(unescape(url)).query) for url in urls]
                self.assertEqual(sum(q.get("prompt_id") == ["x-42"] for q in queries), 3)
                self.assertTrue(all(q.get("utm_source") == ["github"] for q in queries))
                self.assertTrue(all(q.get("utm_medium") == ["awesome_repo"] for q in queries))
                self.assertTrue(all(q.get("utm_campaign") == ["nanobanana3"] for q in queries))

    def test_long_readmes_link_to_full_prompt(self):
        _, entry = sync.choose_entry("42", [candidate()], verified(), {}, "2026-12-08")
        entry["prompt"] = PROMPT * 5000
        pages = build_readme.render_all([entry])
        self.assertIn("(prompts/portraits-fashion.md#x-42)", pages[Path("README.md")])
        self.assertIn(entry["prompt"], pages[Path("prompts/portraits-fashion.md")])
        for path, readme in pages.items():
            if path.name.startswith("README"):
                self.assertLess(len(readme.encode()), build_readme.README_LIMIT)

    def test_categories_come_only_from_source_mapping_or_more(self):
        unmapped = candidate(category="brand-new-source-cat")
        self.assertEqual(sync.prompt_category([unmapped]), "more")
        product = candidate("43", category="product-photography")
        self.assertEqual(sync.prompt_category([product]), "product-ads")
        _, entry = sync.choose_entry("42", [unmapped], verified(), {}, "2026-12-08")
        self.assertEqual(entry["category"], "more")
        pages = build_readme.render_all([entry])
        self.assertIn("- [More](#more) (1)", pages[Path("README.md")])
        self.assertIn("## More\n", pages[Path("README.md")])
        self.assertIn("- [更多](#more) (1)", pages[Path("README.zh-CN.md")])

    def test_chinese_language_normalizes_to_zh_cn(self):
        zh_prompt = "生成一张电影感复古胶片人像，雨夜霓虹反射在潮湿的石板路上，人物撑着透明雨伞回眸微笑。"
        self.assertEqual(sync.prompt_language(zh_prompt, "", "zh"), "zh-CN")
        self.assertEqual(sync.prompt_language(PROMPT, "zh", "zh"), "zh-CN")
        self.assertEqual(sync.prompt_language(PROMPT, "zh-CN", "zh"), "zh-CN")
        self.assertEqual(sync.prompt_language(PROMPT, "", "zh"), "en")

    def test_comparison_table_renders_five_rows_in_all_languages(self):
        _, entry = sync.choose_entry("42", [candidate()], verified(), {}, "2026-12-08")
        pages = build_readme.render_all([entry])
        en = pages[Path("README.md")]
        for expected in (
            "| **Prompt** | Copy, paste, adjust | Already filled in, press create |",
            "| **Modes** | Switch tools to edit photos | Text-to-image and photo edit on one page |",
            "| **Frame** | Set it yourself | 16:9 · 4:3 · 1:1 · 4:5 · 3:4 · 9:16 in one tap |",
            "| **Music video** | Static image only | Turn the picture into a music video |",
            "| **Start** | New account at every tool | Up to **1,300 free credits** |",
        ):
            self.assertIn(expected, en)
        for lang, labels in build_readme.LABELS.items():
            page = pages[build_readme.readme_path(lang)]
            self.assertEqual(len(labels.rows), 5)
            for aspect, copy, click in labels.rows:
                self.assertIn(f"| **{aspect}** | {copy} | {click} |", page)


class RepositoryDataTests(unittest.TestCase):
    def test_published_gallery_data_is_valid_and_clean(self):
        prompts_path = sync.ROOT / "data/prompts.json"
        if not prompts_path.exists():
            self.skipTest("data/prompts.json not generated yet")
        entries = json.loads(prompts_path.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(entries), 100)
        ids = [entry["id"] for entry in entries]
        self.assertEqual(len(ids), len(set(ids)), "duplicate prompt ids found")
        for entry in entries:
            entry_id = entry["id"]
            self.assertIn(entry["category"], sync.CATEGORIES)
            self.assertIn(entry["mode"], {"t2i", "edit"})
            self.assertTrue(entry.get("model"))
            self.assertTrue(entry.get("title"))
            self.assertTrue(entry.get("creator"))
            self.assertTrue(entry.get("post_url"))
            self.assertFalse(sync.prompt_has_web_link(entry["prompt"]), f"web link in {entry_id}")
            self.assertFalse(sync.prompt_has_tool_ad(entry["prompt"]), f"tool ad in {entry_id}")
            txt_path = sync.ROOT / "data/prompts" / f"{entry_id}.txt"
            self.assertTrue(txt_path.exists(), f"missing prompt txt for {entry_id}")
            self.assertEqual(txt_path.read_text(encoding="utf-8"), entry["prompt"])
            preview_path = sync.ROOT / "previews" / f"{entry_id}.jpg"
            self.assertTrue(preview_path.exists(), f"missing preview for {entry_id}")
            dims = sync.jpeg_dimensions(preview_path.read_bytes())
            self.assertIsNotNone(dims, f"invalid JPEG preview for {entry_id}")
            self.assertLessEqual(dims[0], sync.MAX_PREVIEW_WIDTH, f"preview wider than 800px for {entry_id}")
        pages = build_readme.render_all(entries)
        self.assertEqual(sum(p.name.startswith("README") for p in pages), 8)


if __name__ == "__main__":
    unittest.main()
