#!/usr/bin/env python3
import argparse
import re
from dataclasses import dataclass
from html import escape
from pathlib import Path
from urllib.parse import urlencode

try:
    from .sync import CATEGORIES, ROOT, read_local, write_if_changed
except ImportError:
    from sync import CATEGORIES, ROOT, read_local, write_if_changed

PAGE_URL = "https://freebeat.ai/nano-banana-3"
UTM_PARAMS = {
    "utm_source": "github",
    "utm_medium": "awesome_repo",
    "utm_campaign": "nanobanana3",
}
REPO = "https://github.com/freebeatfit/awesome-nano-banana-3-prompts"
README_LIMIT = 512_000
PUBLIC_LISTS = {
    "mofa-si": "https://github.com/mofa-si/awesome-nano-banana-2-1-prompts",
    "tong0619453646-dev": "https://github.com/tong0619453646-dev/awesome-nano-banana-2.1-prompts",
    "ych-chen": "https://github.com/ych-chen/awesome-nano-banana-prompts",
    "EvoLinkAI": "https://github.com/EvoLinkAI/Awesome-Nano-Banana-2-prompt",
    "ZeroLu": "https://github.com/ZeroLu/awesome-nanobanana-pro",
    "ZizheRuan": "https://github.com/ZizheRuan/awesome-nanobanana2",
}


@dataclass(frozen=True)
class Labels:
    language: str
    counts: str
    make: str
    intro: str
    comparison: str
    columns: tuple
    rows: tuple
    contents: str
    categories: tuple
    modes: tuple
    prompt: str
    full_prompt: str
    try_it: str
    skill: str
    skill_text: str
    add: str
    issue: str
    pull_request: str
    star: str
    credits: str
    credit_text: str


LABELS = {
    "en": Labels(
        "English",
        "{prompts} prompts from {creators} creators, updated daily",
        "Make one now",
        "Nano Banana 3 (aka Neon Banana 3) is Google’s upcoming image generation and editing model, building on Nano Banana Pro and Nano Banana 2 / 2.1. "
        "It is expected to bring **4K output**, **transparent PNG backgrounds**, and **mask inpainting** — every prompt below is verified from public creator posts and ready to run.",
        "Copy a prompt vs. one click on Freebeat",
        ("Copy a prompt", "Open it in Freebeat"),
        (
            ("Prompt", "Copy, paste, adjust", "Already filled in, press create"),
            ("Modes", "Switch tools to edit photos", "Text-to-image and photo edit on one page"),
            ("Frame", "Set it yourself", "16:9 · 4:3 · 1:1 · 4:5 · 3:4 · 9:16 in one tap"),
            ("Music video", "Static image only", "Turn the picture into a music video"),
            ("Start", "New account at every tool", "Up to **1,300 free credits**"),
        ),
        "Contents",
        (
            "Portraits, Selfies & Fashion",
            "Product, Food & Ads",
            "Posters, Infographics & Typography",
            "Photo Editing & Restoration",
            "Anime, 3D & Illustration",
            "Scenes, Architecture & Interiors",
            "More",
        ),
        ("Text to image", "Photo edit"),
        "Prompt", "Read the full prompt", "Try on Freebeat",
        "Install as a skill", "Use these prompts in Claude Code or Codex.",
        "Add a prompt", "Submit an issue", "Open a pull request",
        "Star this repo to find it again.",
        "Credits", "Prompts and previews belong to the creators linked on each entry. Thanks to the public lists that led us to their posts.",
    ),
    "pt": Labels(
        "Português",
        "{prompts} prompts de {creators} criadores, com atualização diária",
        "Crie uma imagem agora",
        "O Nano Banana 3 (também chamado de Neon Banana 3) é o próximo modelo de geração e edição de imagens do Google, evoluindo a linha Nano Banana Pro e Nano Banana 2 / 2.1. "
        "Espera-se que traga **saída em 4K**, **PNG transparente** e **inpainting com máscara** — cada prompt abaixo foi verificado no post original e está pronto para rodar.",
        "Copiar um prompt ou abrir com um clique no Freebeat",
        ("Copie um prompt", "Abra no Freebeat"),
        (
            ("Prompt", "Copie, cole e ajuste", "Já preenchido, é só clicar em criar"),
            ("Modos", "Troque de ferramenta para editar fotos", "Texto para imagem e edição de foto na mesma página"),
            ("Formato", "Configure você mesmo", "16:9 · 4:3 · 1:1 · 4:5 · 3:4 · 9:16 em um toque"),
            ("Videoclipe", "Apenas imagem estática", "Transforme a imagem em um videoclipe"),
            ("Início", "Uma conta nova em cada ferramenta", "Até **1.300 créditos grátis**"),
        ),
        "Índice",
        (
            "Retratos, selfies e moda",
            "Produtos, gastronomia e anúncios",
            "Pôsteres, infográficos e tipografia",
            "Edição e restauração de fotos",
            "Anime, 3D e ilustração",
            "Cenas, arquitetura e interiores",
            "Mais",
        ),
        ("Texto para imagem", "Edição de foto"),
        "Prompt", "Leia o prompt completo", "Experimente no Freebeat",
        "Instale como skill", "Use estes prompts no Claude Code ou no Codex.",
        "Adicione um prompt", "Abra uma issue", "Abra um pull request",
        "Dê uma estrela ao repositório para encontrá-lo de novo.",
        "Créditos", "Os prompts e as prévias pertencem aos criadores citados em cada item. Agradecemos às listas públicas que nos levaram às postagens.",
    ),
    "es": Labels(
        "Español",
        "{prompts} prompts de {creators} creadores, con actualizaciones diarias",
        "Crea una imagen ahora",
        "Nano Banana 3 (también conocido como Neon Banana 3) es el próximo modelo de generación y edición de imágenes de Google, sucesor de Nano Banana Pro y Nano Banana 2 / 2.1. "
        "Se espera que incluya **salida en 4K**, **PNG transparente** e **inpainting con máscara**; cada prompt siguiente está verificado en la publicación original y listo para usar.",
        "Copiar un prompt o abrirlo en Freebeat con un clic",
        ("Copia un prompt", "Ábrelo en Freebeat"),
        (
            ("Prompt", "Copia, pega y ajusta", "Ya rellenado, pulsa crear"),
            ("Modos", "Cambia de herramienta para editar fotos", "Texto a imagen y edición de fotos en una sola página"),
            ("Formato", "Ajústalo tú mismo", "16:9 · 4:3 · 1:1 · 4:5 · 3:4 · 9:16 en un toque"),
            ("Videoclip", "Solo imagen fija", "Convierte la imagen en un videoclip"),
            ("Inicio", "Cuenta nueva en cada herramienta", "Hasta **1.300 créditos gratis**"),
        ),
        "Índice",
        (
            "Retratos, selfies y moda",
            "Productos, comida y anuncios",
            "Pósteres, infografías y tipografía",
            "Edición y restauración de fotos",
            "Anime, 3D e ilustración",
            "Escenas, arquitectura e interiores",
            "Más",
        ),
        ("Texto a imagen", "Edición de foto"),
        "Prompt", "Lee el prompt completo", "Pruébalo en Freebeat",
        "Instala la skill", "Usa estos prompts en Claude Code o Codex.",
        "Añade un prompt", "Abre una issue", "Abre un pull request",
        "Dale una estrella al repositorio para volver a encontrarlo.",
        "Créditos", "Los prompts y las imágenes pertenecen a los creadores enlazados en cada entrada. Gracias a las listas públicas que nos llevaron a sus publicaciones.",
    ),
    "ja": Labels(
        "日本語",
        "{creators} 人のクリエイターによる {prompts} 件のプロンプトを毎日更新",
        "今すぐ画像を作る",
        "Nano Banana 3（通称 Neon Banana 3）は、Nano Banana Pro および Nano Banana 2 / 2.1 の後継となる Google の次世代画像生成・編集モデルです。"
        "**4K 出力**、**透過 PNG 背景**、**マスク指定インペインティング**への対応が期待されています。以下のプロンプトはすべて実際の投稿から検証済みです。",
        "プロンプトをコピーするか、Freebeat でワンクリック",
        ("プロンプトをコピー", "Freebeat で開く"),
        (
            ("プロンプト", "コピーして貼り付け、微調整", "入力済み、作成を押すだけ"),
            ("モード", "写真編集のたびに別ツールへ移動", "テキスト生成も写真編集も 1 ページで完結"),
            ("画面比率", "自分で設定", "16:9 · 4:3 · 1:1 · 4:5 · 3:4 · 9:16 をワンタップ"),
            ("ミュージックビデオ", "静止画のまま", "作った画像をそのままミュージックビデオに"),
            ("始め方", "ツールごとにアカウント作成", "最大 **1,300 無料クレジット**"),
        ),
        "目次",
        (
            "ポートレート・自撮り・ファッション",
            "商品写真・フード・広告",
            "ポスター・インフォグラフィック・文字表現",
            "写真編集・修復",
            "アニメ・3D・イラスト",
            "風景・建築・インテリア",
            "その他",
        ),
        ("テキストから画像", "写真編集"),
        "プロンプト", "プロンプト全文を見る", "Freebeat で試す",
        "スキルとしてインストール", "Claude Code や Codex でプロンプトを活用できます。",
        "プロンプトを追加", "Issue を作成", "プルリクエストを作成",
        "また見つけられるように、このリポジトリにスターを付けてください。",
        "クレジット", "プロンプトとプレビューは各項目に記載したクリエイターのものです。投稿を見つけるきっかけとなった公開リストに感謝します。",
    ),
    "ko": Labels(
        "한국어",
        "크리에이터 {creators}명의 프롬프트 {prompts}개, 매일 업데이트",
        "지금 이미지 만들기",
        "Nano Banana 3(일명 Neon Banana 3)는 Nano Banana Pro와 Nano Banana 2 / 2.1의 뒤를 잇는 Google의 차세대 이미지 생성·편집 모델입니다. "
        "**4K 출력**, **투명 PNG 배경**, **마스크 인페인팅** 지원이 예상되며, 아래 프롬프트는 모두 실제 크리에이터 게시물에서 검증되었습니다.",
        "프롬프트 복사 또는 Freebeat에서 원클릭",
        ("프롬프트 복사", "Freebeat에서 열기"),
        (
            ("프롬프트", "복사, 붙여넣기, 수정", "이미 입력됨, 생성만 클릭"),
            ("모드", "사진 편집마다 다른 도구 전환", "텍스트 생성과 사진 편집을 한 페이지에서"),
            ("화면 비율", "직접 설정", "16:9 · 4:3 · 1:1 · 4:5 · 3:4 · 9:16 한 번의 탭으로"),
            ("뮤직비디오", "정지 이미지로 끝", "이미지를 바로 뮤직비디오로 전환"),
            ("시작", "도구마다 새 계정 만들기", "최대 **1,300 무료 크레딧**"),
        ),
        "목차",
        (
            "인물, 셀카 및 패션",
            "제품, 푸드 및 광고",
            "포스터, 인포그래픽 및 타이포그래피",
            "사진 편집 및 복원",
            "애니메이션, 3D 및 일러스트",
            "장면, 건축 및 인테리어",
            "기타",
        ),
        ("텍스트 투 이미지", "사진 편집"),
        "프롬프트", "전체 프롬프트 보기", "Freebeat에서 사용해 보기",
        "스킬 설치", "Claude Code나 Codex에서 이 프롬프트를 사용하세요.",
        "프롬프트 추가", "이슈 등록", "풀 리퀘스트 열기",
        "다시 찾을 수 있도록 저장소에 별을 남겨 주세요.",
        "크레딧", "프롬프트와 미리보기는 각 항목에 링크된 크리에이터의 것입니다. 원본 게시물을 찾게 해 준 공개 목록에 감사드립니다.",
    ),
    "de": Labels(
        "Deutsch",
        "{prompts} Prompts von {creators} Kreativen, täglich aktualisiert",
        "Jetzt ein Bild erstellen",
        "Nano Banana 3 (auch Neon Banana 3) ist Googles kommendes Modell für Bildgenerierung und -bearbeitung nach Nano Banana Pro sowie Nano Banana 2 / 2.1. "
        "Erwartet werden **4K-Ausgabe**, **transparente PNG-Hintergründe** und **Masken-Inpainting** — jeder Prompt unten ist am Originalbeitrag geprüft und sofort startklar.",
        "Prompt kopieren oder mit einem Klick in Freebeat öffnen",
        ("Prompt kopieren", "In Freebeat öffnen"),
        (
            ("Prompt", "Kopieren, einfügen, anpassen", "Schon ausgefüllt, auf Erstellen klicken"),
            ("Modi", "Zum Bearbeiten das Tool wechseln", "Text-zu-Bild und Fotobearbeitung auf einer Seite"),
            ("Format", "Selbst einstellen", "16:9 · 4:3 · 1:1 · 4:5 · 3:4 · 9:16 mit einem Klick"),
            ("Musikvideo", "Nur ein Standbild", "Mach aus dem Bild ein Musikvideo"),
            ("Start", "Neues Konto bei jedem Tool", "Bis zu **1.300 Gratis-Credits**"),
        ),
        "Inhalt",
        (
            "Porträts, Selfies & Mode",
            "Produkt, Food & Werbung",
            "Poster, Infografiken & Typografie",
            "Fotobearbeitung & Restaurierung",
            "Anime, 3D & Illustration",
            "Szenen, Architektur & Interieur",
            "Mehr",
        ),
        ("Text zu Bild", "Fotobearbeitung"),
        "Prompt", "Ganzen Prompt lesen", "In Freebeat ausprobieren",
        "Als Skill installieren", "Nutze diese Prompts in Claude Code oder Codex.",
        "Prompt hinzufügen", "Issue erstellen", "Pull Request öffnen",
        "Gib dem Repository einen Stern, damit du es wiederfindest.",
        "Danksagung", "Prompts und Vorschaubilder gehören den verlinkten Kreativen. Danke an die öffentlichen Listen, über die wir ihre Beiträge gefunden haben.",
    ),
    "fr": Labels(
        "Français",
        "{prompts} prompts de {creators} créateurs, avec une mise à jour quotidienne",
        "Créez une image maintenant",
        "Nano Banana 3 (aussi appelé Neon Banana 3) est le prochain modèle de génération et de retouche d’images de Google, après Nano Banana Pro et Nano Banana 2 / 2.1. "
        "Il devrait apporter la **sortie 4K**, les **PNG à fond transparent** et l’**inpainting par masque** — chaque prompt ci-dessous est vérifié sur le post d’origine et prêt à l’emploi.",
        "Copier un prompt ou l’ouvrir en un clic dans Freebeat",
        ("Copiez un prompt", "Ouvrez-le dans Freebeat"),
        (
            ("Prompt", "Copiez, collez, ajustez", "Déjà rempli, cliquez sur créer"),
            ("Modes", "Changez d’outil pour retoucher", "Texte vers image et retouche photo sur une seule page"),
            ("Format", "Réglez-le vous-même", "16:9 · 4:3 · 1:1 · 4:5 · 3:4 · 9:16 en un clic"),
            ("Clip musical", "Image fixe uniquement", "Transformez l’image en clip musical"),
            ("Départ", "Un nouveau compte sur chaque outil", "Jusqu’à **1 300 crédits gratuits**"),
        ),
        "Sommaire",
        (
            "Portraits, selfies et mode",
            "Produits, cuisine et publicité",
            "Affiches, infographies et typographie",
            "Retouche et restauration photo",
            "Anime, 3D et illustration",
            "Scènes, architecture et intérieurs",
            "Autres",
        ),
        ("Texte vers image", "Retouche photo"),
        "Prompt", "Lire le prompt complet", "Essayer sur Freebeat",
        "Installer comme skill", "Utilisez ces prompts dans Claude Code ou Codex.",
        "Ajouter un prompt", "Ouvrir une issue", "Ouvrir une pull request",
        "Ajoutez une étoile au dépôt pour le retrouver.",
        "Crédits", "Les prompts et aperçus appartiennent aux créateurs cités. Merci aux listes publiques qui nous ont menés à leurs publications.",
    ),
    "zh-CN": Labels(
        "简体中文",
        "收录 {creators} 位创作者的 {prompts} 条提示词，每日更新",
        "现在就做一张图",
        "Nano Banana 3（又名 Neon Banana 3）是 Google 即将推出的新一代图像生成与编辑模型，承接 Nano Banana Pro 与 Nano Banana 2 / 2.1。"
        "预计支持 **4K 出图**、**透明背景 PNG** 与 **蒙版局部重绘（Mask Inpainting）**——下方每条提示词均对照作者原帖核验，点开就能用。",
        "复制提示词，还是一键打开 Freebeat",
        ("复制提示词", "在 Freebeat 打开"),
        (
            ("提示词", "复制、粘贴、自己调", "已填好，直接点生成"),
            ("模式", "文生图和改图来回切工具", "文生图与照片编辑同页搞定"),
            ("画面比例", "自己设置", "一键切换 16:9 · 4:3 · 1:1 · 4:5 · 3:4 · 9:16"),
            ("音乐视频", "只能得到静态图", "直接把成品图做成一支音乐视频"),
            ("开始", "每个工具都要重注册账号", "最高领 **1,300 免费积分**"),
        ),
        "目录",
        (
            "人像、自拍与时尚",
            "商品、美食与广告",
            "海报、信息图与文字排版",
            "修图与照片修复",
            "动漫、3D 与插画",
            "场景、建筑与室内",
            "更多",
        ),
        ("文生图", "照片编辑"),
        "提示词", "阅读完整提示词", "在 Freebeat 试做",
        "安装为技能", "在 Claude Code 或 Codex 中使用这些提示词。",
        "提交提示词", "提交 Issue", "发起 Pull Request",
        "给仓库点个 Star，下次直接找到。",
        "鸣谢", "提示词和预览图归每条所链接的创作者所有。感谢这些公开列表帮我们找到作者原帖。",
    ),
}


def freebeat_url(prompt_id=None):
    query = {"prompt_id": prompt_id} if prompt_id else {}
    query.update(UTM_PARAMS)
    return f"{PAGE_URL}?{urlencode(query)}"


def readme_path(language):
    return Path("README.md" if language == "en" else f"README.{language}.md")


def code_block(prompt):
    longest = max((len(run) for run in re.findall(r"`+", prompt)), default=0)
    fence = "`" * max(3, longest + 1)
    return f"{fence}text\n{prompt}\n{fence}"


def image_link(entry, width, prefix=""):
    url = escape(freebeat_url(entry["id"]), quote=True)
    title = escape(entry["title"], quote=True)
    path = f"{prefix}previews/{entry['id']}.jpg"
    return f'<a href="{url}"><img src="{path}" width="{width}" alt="{title}" title="{title}"></a>'


def rank(entry):
    return -entry.get("likes", 0), entry["id"]


def hero(grouped):
    picks = []
    for group in grouped.values():
        if group:
            picks.append(group[0])
    picked = {entry["id"] for entry in picks}
    extras = sorted(
        (entry for group in grouped.values() for entry in group if entry["id"] not in picked),
        key=rank,
    )
    return (picks + extras)[:9]


def mode_label(mode, labels):
    return labels.modes[1] if mode == "edit" else labels.modes[0]


def render_entry(entry, labels, compact, prefix=""):
    entry_id = entry["id"]
    text = entry["prompt"]
    model = entry.get("model") or "Nano Banana Pro"
    mode = mode_label(entry.get("mode", "t2i"), labels)
    lines = [
        f'<a id="{entry_id}"></a>',
        f"### {escape(entry['title'])}",
        "",
        image_link(entry, 260, prefix),
        "",
        f"[@{entry['creator']}]({entry['post_url']}) · {escape(model)} · {mode} · **[{labels.try_it} →]({freebeat_url(entry_id)})**",
        "",
        "<details>",
        f"<summary>{labels.prompt}</summary>",
        "",
        code_block("\n".join(text.splitlines()[:3])[:250] + "…" if compact else text),
        "",
    ]
    if compact:
        lines += [f"[{labels.full_prompt}](prompts/{entry['category']}.md#{entry_id})", ""]
    lines += ["</details>", ""]
    return "\n".join(lines)


def render_readme(language, grouped, compact):
    labels = LABELS[language]
    entries = [entry for group in grouped.values() for entry in group]
    names = dict(zip(CATEGORIES, labels.categories, strict=True))
    language_row = " | ".join(
        f"**{other.language}**" if code == language else f"[{other.language}]({readme_path(code)})"
        for code, other in LABELS.items()
    )
    counts = labels.counts.format(prompts=len(entries), creators=len({e["creator"].lower() for e in entries}))
    lines = [language_row, "", "# Awesome Nano Banana 3 Prompts", ""]
    images = hero(grouped)
    for start in range(0, len(images), 3):
        cells = " ".join(image_link(entry, 240) for entry in images[start:start + 3])
        lines.append(f'<p align="center">{cells}</p>')
    lines += [
        "", f"**{counts}**", "",
        f"**[▶ {labels.make} →]({freebeat_url()})**", "",
        labels.intro, "", f"## {labels.comparison}", "",
        f"|  | {labels.columns[0]} | {labels.columns[1]} |",
        "| --- | --- | --- |",
    ]
    lines.extend(f"| **{aspect}** | {copy} | {click} |" for aspect, copy, click in labels.rows)
    lines += ["", f"## {labels.contents}", ""]
    lines.extend(f"- [{names[key]}](#{key}) ({len(group)})" for key, group in grouped.items() if group)
    lines += [f"- [{labels.skill}](#install-as-a-skill)", f"- [{labels.add}](#add-a-prompt)", ""]
    for key, group in grouped.items():
        if group:
            lines += [f'<a id="{key}"></a>', f"## {names[key]}", ""]
            lines.extend(render_entry(entry, labels, compact) for entry in group)
    sources = " · ".join(f"[{name}]({url})" for name, url in PUBLIC_LISTS.items())
    lines += [
        '<a id="install-as-a-skill"></a>', f"## {labels.skill}", "",
        f"{labels.skill_text} [SKILL.md](SKILL.md)", "",
        '<a id="add-a-prompt"></a>', f"## {labels.add}", "",
        f"[{labels.issue}]({REPO}/issues/new?template=add-a-prompt.yml) · "
        f"[{labels.pull_request}]({REPO}/compare)", "",
        f"★ **{labels.star}**", "", f"## {labels.credits}", "",
        labels.credit_text + " " + sources, "", "[MIT](LICENSE)", "",
    ]
    return "\n".join(lines)


def render_all(entries):
    grouped = {category: [] for category in CATEGORIES}
    for entry in sorted(entries, key=rank):
        grouped[entry["category"]].append(entry)
    pages = {readme_path(lang): render_readme(lang, grouped, compact=False) for lang in LABELS}
    if all(len(page.encode("utf-8")) < README_LIMIT for page in pages.values()):
        return pages
    pages = {readme_path(lang): render_readme(lang, grouped, compact=True) for lang in LABELS}
    if any(len(page.encode("utf-8")) >= README_LIMIT for page in pages.values()):
        raise ValueError("README exceeds the 512 KB limit even with prompt excerpts")
    for category, title in zip(CATEGORIES, LABELS["en"].categories, strict=True):
        if grouped[category]:
            rendered = "\n".join(render_entry(entry, LABELS["en"], False, "../") for entry in grouped[category])
            pages[Path("prompts") / f"{category}.md"] = f"# {title}\n\n[Back to the gallery](../README.md#{category})\n\n{rendered}"
    return pages


def main():
    parser = argparse.ArgumentParser(description="Generate the localized Nano Banana 3 galleries.")
    parser.add_argument("--check", action="store_true", help="Fail if generated Markdown is stale.")
    args = parser.parse_args()
    entries = read_local(ROOT / "data/prompts.json", None)
    if entries is None:
        parser.error("data/prompts.json is missing; run scripts/sync.py first")
    stale = []
    for name, page in render_all(entries).items():
        path = ROOT / name
        expected = page.encode("utf-8")
        if args.check:
            if not path.exists() or path.read_bytes() != expected:
                stale.append(str(name))
        else:
            write_if_changed(path, expected)
    if stale:
        print("Stale files: " + ", ".join(stale))
        return 1
    print("README and category pages are current." if args.check else "Generated README and category pages.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
