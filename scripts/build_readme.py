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
        "Google released **Nano Banana 3** (officially **Gemini Nano Banana 3**; nicknamed *Neon Banana 3* before launch) on December 8, 2026, bringing **precise object-level and mask edits**, **layer decomposition**, **layered SVG with live editable text**, **transparent backgrounds**, **custom styles from reference images**, and **native 1K/2K generation with upscale to 4K/8K**. "
        "Every prompt below is verified from a public creator post (Nano Banana 2.1, Pro and 2) and is ready to run on Nano Banana 3; new Nano Banana 3 posts join through the daily sync.",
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
        "O Google lançou o **Nano Banana 3** (oficialmente **Gemini Nano Banana 3**; apelidado de *Neon Banana 3* antes do lançamento) em 8 de dezembro de 2026, trazendo **edição precisa de objetos e por máscara**, **decomposição em camadas**, **SVG em camadas com texto editável ao vivo**, **fundos transparentes**, **estilos personalizados a partir de imagens de referência** e **geração nativa em 1K/2K com upscale para 4K/8K**. "
        "Cada prompt abaixo foi verificado em uma postagem pública de criador (Nano Banana 2.1, Pro e 2) e está pronto para rodar no Nano Banana 3; novas postagens de Nano Banana 3 entram pela sincronização diária.",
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
        "Google lanzó **Nano Banana 3** (oficialmente **Gemini Nano Banana 3**; apodado *Neon Banana 3* antes del lanzamiento) el 8 de diciembre de 2026, con **edición precisa de objetos y mediante máscara**, **descomposición en capas**, **SVG en capas con texto editable en vivo**, **fondos transparentes**, **estilos personalizados a partir de imágenes de referencia** y **generación nativa en 1K/2K con escalado hasta 4K/8K**. "
        "Cada prompt a continuación está verificado a partir de una publicación pública de un creador (Nano Banana 2.1, Pro y 2) y listo para ejecutarse en Nano Banana 3; las nuevas publicaciones de Nano Banana 3 se incorporan con la sincronización diaria.",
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
        "Google は 2026 年 12 月 8 日に **Nano Banana 3**（正式名称：**Gemini Nano Banana 3**、発表前の通称：*Neon Banana 3*）をリリースしました。**精密なオブジェクト単位・マスク編集**、**レイヤー分解**、**ライブ編集可能なテキスト付きレイヤー SVG**、**透過背景**、**参照画像からのカスタムスタイル**、**ネイティブ 1K/2K 生成と 4K/8K アップスケール**に対応しています。"
        "以下のプロンプトはすべてクリエイターの公開投稿（Nano Banana 2.1 / Pro / 2）から検証済みで、Nano Banana 3 でそのまま実行できます。新しい Nano Banana 3 の投稿は毎日の同期で追加されます。",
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
        "Google은 2026년 12월 8일 **Nano Banana 3**(공식 명칭 **Gemini Nano Banana 3**, 출시 전 별칭 *Neon Banana 3*)를 출시했습니다. **정밀한 객체 단위 및 마스크 편집**, **레이어 분해**, **실시간 편집 가능한 텍스트가 포함된 레이어 SVG**, **투명 배경**, **참조 이미지 기반 커스텀 스타일**, **네이티브 1K/2K 생성 및 4K/8K 업스케일**을 지원합니다. "
        "아래의 모든 프롬프트는 크리에이터의 공개 게시물(Nano Banana 2.1 / Pro / 2)에서 검증되었으며 Nano Banana 3에서 바로 실행할 수 있습니다. 새로운 Nano Banana 3 게시물은 매일 동기화를 통해 추가됩니다.",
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
        "Google hat **Nano Banana 3** (offiziell **Gemini Nano Banana 3**; vor dem Start als *Neon Banana 3* bekannt) am 8. Dezember 2026 veröffentlicht — mit **präziser Objekt- und Maskenbearbeitung**, **Ebenenzerlegung**, **mehrschichtigem SVG mit live bearbeitbarem Text**, **transparenten Hintergründen**, **eigenen Stilen aus Referenzbildern** sowie **nativer 1K/2K-Erzeugung mit Upscaling auf 4K/8K**. "
        "Jeder Prompt unten ist anhand eines öffentlichen Beitrags von Kreativen (Nano Banana 2.1, Pro und 2) geprüft und sofort für Nano Banana 3 einsatzbereit; neue Beiträge zu Nano Banana 3 kommen über die tägliche Synchronisierung hinzu.",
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
        "Google a lancé **Nano Banana 3** (officiellement **Gemini Nano Banana 3** ; surnommé *Neon Banana 3* avant sa sortie) le 8 décembre 2026, avec **l’édition précise par objet et par masque**, la **décomposition en calques**, le **SVG en calques avec texte éditable en direct**, les **fonds transparents**, les **styles personnalisés à partir d’images de référence** et la **génération native 1K/2K avec mise à l’échelle jusqu’en 4K/8K**. "
        "Chaque prompt ci-dessous est vérifié à partir d’une publication publique de créateur (Nano Banana 2.1, Pro et 2) et prêt à tourner sur Nano Banana 3 ; les nouvelles publications Nano Banana 3 s’ajoutent via la synchronisation quotidienne.",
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
        "Google 已于 2026 年 12 月 8 日正式发布 **Nano Banana 3**（官方名称 **Gemini Nano Banana 3**，发布前别称 *Neon Banana 3*），带来**精细的对象级与蒙版编辑**、**图层拆解**、**带可实时编辑文字的分层 SVG**、**透明背景**、**基于参考图的自定义风格**，以及**原生 1K/2K 出图并支持超分至 4K/8K**。"
        "下方每条提示词均对照创作者公开原帖核验（来自 Nano Banana 2.1、Pro 和 2），可直接在 Nano Banana 3 上运行；新的 Nano Banana 3 帖子会通过每日同步加入。",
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
