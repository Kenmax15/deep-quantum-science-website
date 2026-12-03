"""Textes de l'e-mail dans chaque langue. L'anglais est la langue par défaut.

L'e-mail s'adresse directement à l'abonné (« you », « vous », « Sie », « usted »),
dans un registre poli. Pour ajouter une langue, copier le bloc "en" et le traduire ;
l'abonné la choisit à l'inscription (champ "lang" du profil).
"""
from __future__ import annotations

DEFAULT_LANG = "en"

STRINGS = {
    "en": {
        "date_fmt": "%d %b %Y",
        "language_name": "English",
        "subject_one": "{name}, 1 new arXiv paper for you today",
        "subject_other": "{name}, {n} new arXiv papers for you today",
        "subject_none": "{name}, no closely matching arXiv paper today",
        "hello": "Hello {name},",
        "hello_anon": "Hello,",
        "intro_one": "Here is the new arXiv paper announced today that best matches your research interests.",
        "intro_other": "Here are the {n} new arXiv papers announced today that best match your research interests, ranked for you.",
        "none": "No new paper announced today closely matches your interests. Rather than send you loosely related work, we will be back tomorrow.",
        "why": "Why this is relevant to you",
        "fallback_theme": "It matches your interest in: {theme}.",
        "fallback_seed": "It is close to your own paper “{title}”.",
        "fallback_kw": "It mentions {kw}, one of your keywords.",
        "read": "Read on arXiv",
        "header": "Your arXiv digest",
        "signoff": "Enjoy your reading,<br>Deep Quantum Science",
        "manage": "Edit my topics or language",
        "unsub": "Unsubscribe",
        "ack": "Thank you to arXiv for use of its open access interoperability.",
        "et_al": "et al.",
        "llm_style": "Address the reader directly as \"you\", in a friendly but professional tone.",
    },
    "fr": {
        "date_fmt": "%d/%m/%Y",
        "language_name": "French",
        "subject_one": "{name}, 1 nouvel article arXiv pour vous aujourd'hui",
        "subject_other": "{name}, {n} nouveaux articles arXiv pour vous aujourd'hui",
        "subject_none": "{name}, pas d'article arXiv vraiment proche de vos thèmes aujourd'hui",
        "hello": "Bonjour {name},",
        "hello_anon": "Bonjour,",
        "intro_one": "Voici le nouvel article arXiv annoncé aujourd'hui le plus proche de vos thèmes de recherche.",
        "intro_other": "Voici les {n} nouveaux articles arXiv annoncés aujourd'hui les plus proches de vos thèmes de recherche, classés pour vous.",
        "none": "Aucun nouvel article annoncé aujourd'hui ne correspond vraiment à vos thèmes. Plutôt que de vous envoyer des travaux approximatifs, nous revenons demain.",
        "why": "Pourquoi cela vous concerne",
        "fallback_theme": "Il rejoint votre intérêt pour : {theme}.",
        "fallback_seed": "Il est proche de votre article « {title} ».",
        "fallback_kw": "Il mentionne {kw}, l'un de vos mots-clés.",
        "read": "Lire sur arXiv",
        "header": "Votre veille arXiv",
        "signoff": "Bonne lecture,<br>Deep Quantum Science",
        "manage": "Modifier mes thèmes ou ma langue",
        "unsub": "Se désabonner",
        "ack": "Merci à arXiv pour l'utilisation de son interopérabilité en libre accès.",
        "et_al": "et al.",
        "llm_style": "Address the reader directly using the formal \"vous\".",
    },
    "de": {
        "date_fmt": "%d.%m.%Y",
        "language_name": "German",
        "subject_one": "{name}, 1 neues arXiv-Paper für Sie heute",
        "subject_other": "{name}, {n} neue arXiv-Paper für Sie heute",
        "subject_none": "{name}, heute kein passendes arXiv-Paper",
        "hello": "Guten Tag {name},",
        "hello_anon": "Guten Tag,",
        "intro_one": "Hier ist das heute angekündigte arXiv-Paper, das am besten zu Ihren Forschungsthemen passt.",
        "intro_other": "Hier sind die {n} heute angekündigten arXiv-Paper, die am besten zu Ihren Forschungsthemen passen, für Sie sortiert.",
        "none": "Heute passt kein neu angekündigtes Paper wirklich zu Ihren Themen. Statt Ihnen entfernt verwandte Arbeiten zu schicken, melden wir uns morgen wieder.",
        "why": "Warum das für Sie relevant ist",
        "fallback_theme": "Es passt zu Ihrem Interesse an: {theme}.",
        "fallback_seed": "Es steht Ihrem eigenen Paper „{title}“ nahe.",
        "fallback_kw": "Es erwähnt {kw}, eines Ihrer Stichwörter.",
        "read": "Auf arXiv lesen",
        "header": "Ihr arXiv-Überblick",
        "signoff": "Viel Freude beim Lesen,<br>Deep Quantum Science",
        "manage": "Themen oder Sprache ändern",
        "unsub": "Abmelden",
        "ack": "Vielen Dank an arXiv für die Nutzung seiner Open-Access-Schnittstellen.",
        "et_al": "u. a.",
        "llm_style": "Address the reader directly using the formal \"Sie\".",
    },
    "es": {
        "date_fmt": "%d/%m/%Y",
        "language_name": "Spanish",
        "subject_one": "{name}, 1 nuevo artículo de arXiv para usted hoy",
        "subject_other": "{name}, {n} nuevos artículos de arXiv para usted hoy",
        "subject_none": "{name}, hoy no hay ningún artículo de arXiv muy cercano a sus temas",
        "hello": "Hola, {name}:",
        "hello_anon": "Hola:",
        "intro_one": "Este es el nuevo artículo de arXiv anunciado hoy que mejor encaja con sus temas de investigación.",
        "intro_other": "Estos son los {n} nuevos artículos de arXiv anunciados hoy que mejor encajan con sus temas de investigación, ordenados para usted.",
        "none": "Ningún artículo anunciado hoy encaja realmente con sus temas. En lugar de enviarle trabajos poco relacionados, volveremos mañana.",
        "why": "Por qué le interesa",
        "fallback_theme": "Coincide con su interés en: {theme}.",
        "fallback_seed": "Está cerca de su propio artículo «{title}».",
        "fallback_kw": "Menciona {kw}, una de sus palabras clave.",
        "read": "Leer en arXiv",
        "header": "Su resumen de arXiv",
        "signoff": "Buena lectura,<br>Deep Quantum Science",
        "manage": "Cambiar mis temas o idioma",
        "unsub": "Darse de baja",
        "ack": "Gracias a arXiv por el uso de su interoperabilidad de acceso abierto.",
        "et_al": "et al.",
        "llm_style": "Address the reader directly using the formal \"usted\".",
    },
}


def lang_of(subscriber: dict) -> str:
    lang = (subscriber.get("lang") or DEFAULT_LANG).lower()[:2]
    return lang if lang in STRINGS else DEFAULT_LANG


def t(lang: str) -> dict:
    return STRINGS.get(lang, STRINGS[DEFAULT_LANG])
