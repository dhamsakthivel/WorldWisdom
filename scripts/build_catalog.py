#!/usr/bin/env python3
"""Write bibliographic catalog metadata. No passages are invented here."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "catalog" / "works.json"

WORKS = [
    ("thirukkural", "Thirukkural", "Tiruvalluvar", "Tamil", "phase1_published"),
    ("bhagavad-gita", "Bhagavad Gita", "Traditional", "Sanskrit", "catalogued"),
    ("dhammapada", "Dhammapada", "Traditional", "Pali", "catalogued"),
    ("meditations", "Meditations", "Marcus Aurelius", "Greek", "catalogued"),
    ("tao-te-ching", "Tao Te Ching", "Laozi", "Chinese", "catalogued"),
    ("akananuru", "Akananuru", "Sangam poets", "Tamil", "catalogued"),
    ("purananuru", "Purananuru", "Sangam poets", "Tamil", "catalogued"),
    ("narrinai", "Narrinai", "Sangam poets", "Tamil", "catalogued"),
    ("kuruntokai", "Kuruntokai", "Sangam poets", "Tamil", "catalogued"),
    ("ainkurunuru", "Ainkurunuru", "Sangam poets", "Tamil", "catalogued"),
    ("patirruppattu", "Patirruppattu", "Sangam poets", "Tamil", "catalogued"),
    ("paripatal", "Paripatal", "Sangam poets", "Tamil", "catalogued"),
    ("kalittokai", "Kalittokai", "Sangam poets", "Tamil", "catalogued"),
    ("tirumurukarruppatai", "Tirumurukarruppatai", "Nakkirar", "Tamil", "catalogued"),
    ("porunararruppatai", "Porunararruppatai", "Mutattamakanniyar", "Tamil", "catalogued"),
    ("cirupanarruppatai", "Cirupanarruppatai", "Nattattanar", "Tamil", "catalogued"),
    ("perumpanarruppatai", "Perumpanarruppatai", "Uruttirankannanar", "Tamil", "catalogued"),
    ("mullaippattu", "Mullaippattu", "Napputanar", "Tamil", "catalogued"),
    ("maturaikkanci", "Maturaikkanci", "Mankuti Marutanar", "Tamil", "catalogued"),
    ("nedunalvadai", "Nedunalvadai", "Nakkirar", "Tamil", "catalogued"),
    ("kurincippattu", "Kurincippattu", "Kapilar", "Tamil", "catalogued"),
    ("pattinappalai", "Pattinappalai", "Uruttirankannanar", "Tamil", "catalogued"),
    ("malaipatukatam", "Malaipatukatam", "Perunkaucikanar", "Tamil", "catalogued"),
    ("silappatikaram", "Silappatikaram", "Ilanko Atikal", "Tamil", "catalogued"),
    ("manimekalai", "Manimekalai", "Cattanar", "Tamil", "catalogued"),
    ("nalatiyar", "Nalatiyar", "Jain poets", "Tamil", "catalogued"),
    ("pazhamozhi-nanuru", "Pazhamozhi Nanuru", "Munrurai Araiyanar", "Tamil", "catalogued"),
    ("inna-narpatu", "Inna Narpatu", "Kapilar", "Tamil", "catalogued"),
    ("iniyavai-narpatu", "Iniyavai Narpatu", "Putancentanar", "Tamil", "catalogued"),
    ("tirikatukam", "Tirikatukam", "Nallatanar", "Tamil", "catalogued"),
    ("acar-kovai", "Acarakkovai", "Peruvayin Mulliyar", "Tamil", "catalogued"),
    ("mutumozhikkanci", "Mutumozhikkanci", "Maturai Kutalur Kilar", "Tamil", "catalogued"),
    ("elati", "Elati", "Kanimetaviyar", "Tamil", "catalogued"),
    ("tirikatukam-related", "Cirupancamulam", "Kariyasan", "Tamil", "catalogued"),
    ("inna-related", "Titamoli", "Unknown", "Tamil", "catalogued"),
    ("isha-upanishad", "Isha Upanishad", "Traditional", "Sanskrit", "catalogued"),
    ("kena-upanishad", "Kena Upanishad", "Traditional", "Sanskrit", "catalogued"),
    ("katha-upanishad", "Katha Upanishad", "Traditional", "Sanskrit", "catalogued"),
    ("prashna-upanishad", "Prashna Upanishad", "Traditional", "Sanskrit", "catalogued"),
    ("mundaka-upanishad", "Mundaka Upanishad", "Traditional", "Sanskrit", "catalogued"),
    ("mandukya-upanishad", "Mandukya Upanishad", "Traditional", "Sanskrit", "catalogued"),
    ("taittiriya-upanishad", "Taittiriya Upanishad", "Traditional", "Sanskrit", "catalogued"),
    ("aitareya-upanishad", "Aitareya Upanishad", "Traditional", "Sanskrit", "catalogued"),
    ("chandogya-upanishad", "Chandogya Upanishad", "Traditional", "Sanskrit", "catalogued"),
    ("brihadaranyaka-upanishad", "Brihadaranyaka Upanishad", "Traditional", "Sanskrit", "catalogued"),
    ("svetasvatara-upanishad", "Svetasvatara Upanishad", "Traditional", "Sanskrit", "catalogued"),
    ("maitri-upanishad", "Maitri Upanishad", "Traditional", "Sanskrit", "catalogued"),
    ("ramayana", "Ramayana", "Valmiki", "Sanskrit", "catalogued"),
    ("mahabharata", "Mahabharata", "Vyasa", "Sanskrit", "catalogued"),
    ("panchatantra", "Panchatantra", "Vishnu Sharma", "Sanskrit", "catalogued"),
    ("hitopadesha", "Hitopadesha", "Narayana", "Sanskrit", "catalogued"),
    ("yoga-sutras", "Yoga Sutras", "Patanjali", "Sanskrit", "catalogued"),
    ("arthashastra", "Arthashastra", "Kautilya", "Sanskrit", "catalogued"),
    ("manusmriti", "Manusmriti", "Traditional", "Sanskrit", "catalogued"),
    ("sutta-nipata", "Sutta Nipata", "Traditional", "Pali", "catalogued"),
    ("udana", "Udana", "Traditional", "Pali", "catalogued"),
    ("itivuttaka", "Itivuttaka", "Traditional", "Pali", "catalogued"),
    ("theragatha", "Theragatha", "Traditional", "Pali", "catalogued"),
    ("therigatha", "Therigatha", "Traditional", "Pali", "catalogued"),
    ("milinda-panha", "Milinda Panha", "Traditional", "Pali", "catalogued"),
    ("visuddhimagga", "Visuddhimagga", "Buddhaghosa", "Pali", "catalogued"),
    ("bodhicaryavatara", "Bodhicaryavatara", "Shantideva", "Sanskrit", "catalogued"),
    ("tattvartha-sutra", "Tattvartha Sutra", "Umaswati", "Sanskrit", "catalogued"),
    ("samayasara", "Samayasara", "Kundakunda", "Prakrit", "catalogued"),
    ("uttaradhyayana", "Uttaradhyayana Sutra", "Traditional", "Prakrit", "catalogued"),
    ("acaranga", "Acaranga Sutra", "Traditional", "Prakrit", "catalogued"),
    ("analects", "Analects", "Confucius", "Chinese", "catalogued"),
    ("mencius", "Mencius", "Mengzi", "Chinese", "catalogued"),
    ("great-learning", "Great Learning", "Traditional", "Chinese", "catalogued"),
    ("doctrine-of-the-mean", "Doctrine of the Mean", "Traditional", "Chinese", "catalogued"),
    ("zhuangzi", "Zhuangzi", "Zhuang Zhou", "Chinese", "catalogued"),
    ("iliad", "Iliad", "Homer", "Greek", "catalogued"),
    ("odyssey", "Odyssey", "Homer", "Greek", "catalogued"),
    ("apology", "Apology", "Plato", "Greek", "catalogued"),
    ("republic", "Republic", "Plato", "Greek", "catalogued"),
    ("phaedo", "Phaedo", "Plato", "Greek", "catalogued"),
    ("nicomachean-ethics", "Nicomachean Ethics", "Aristotle", "Greek", "catalogued"),
    ("politics", "Politics", "Aristotle", "Greek", "catalogued"),
    ("enchiridion", "Enchiridion", "Epictetus", "Greek", "catalogued"),
    ("discourses", "Discourses", "Epictetus", "Greek", "catalogued"),
    ("letters-seneca", "Moral Letters", "Seneca", "Latin", "catalogued"),
    ("on-duties", "On Duties", "Cicero", "Latin", "catalogued"),
    ("on-friendship", "On Friendship", "Cicero", "Latin", "catalogued"),
    ("lucretius", "On the Nature of Things", "Lucretius", "Latin", "catalogued"),
    ("aeneid", "Aeneid", "Virgil", "Latin", "catalogued"),
    ("proverbs", "Proverbs", "Traditional", "Hebrew", "catalogued"),
    ("ecclesiastes", "Ecclesiastes", "Traditional", "Hebrew", "catalogued"),
    ("job", "Job", "Traditional", "Hebrew", "catalogued"),
    ("psalms-wisdom", "Wisdom Psalms selection", "Traditional", "Hebrew", "catalogued"),
    ("sermon-on-the-mount", "Sermon on the Mount", "Traditional", "Greek", "catalogued"),
    ("james", "Letter of James", "Traditional", "Greek", "catalogued"),
    ("quran-wisdom-selection", "Quran wisdom selection", "Traditional", "Arabic", "catalogued"),
    ("nahj-al-balagha", "Nahj al-Balagha", "Traditional", "Arabic", "catalogued"),
    ("masnavi-selection", "Masnavi selection", "Rumi", "Persian", "catalogued"),
    ("gulistan", "Gulistan", "Saadi", "Persian", "catalogued"),
    ("bustan", "Bustan", "Saadi", "Persian", "catalogued"),
    ("shahnameh-wisdom", "Shahnameh wisdom selection", "Ferdowsi", "Persian", "catalogued"),
    ("conference-of-birds", "The Conference of the Birds", "Attar", "Persian", "catalogued"),
    ("rubaiyat-selection", "Ruba'iyat selection", "Khayyam", "Persian", "catalogued"),
    ("instruction-of-ptahhotep", "Instruction of Ptahhotep", "Ptahhotep", "Egyptian", "catalogued"),
    ("instruction-of-amenemope", "Instruction of Amenemope", "Amenemope", "Egyptian", "catalogued"),
    ("book-of-the-dead-ethics", "Egyptian ethical selections", "Traditional", "Egyptian", "catalogued"),
    ("epic-of-gilgamesh", "Epic of Gilgamesh", "Traditional", "Akkadian", "catalogued"),
    ("avvesta-gathas", "Gathas", "Traditional", "Avestan", "catalogued"),
    ("guru-granth-wisdom", "Guru Granth Sahib wisdom selection", "Traditional", "Punjabi", "catalogued"),
    ("basavanna-vachanas", "Vachanas", "Basavanna", "Kannada", "catalogued"),
    ("tukaram-abhangs", "Abhangs", "Tukaram", "Marathi", "catalogued"),
    ("kabir-doha", "Doha", "Kabir", "Hindi", "catalogued"),
    ("tiruppavai", "Tiruppavai", "Andal", "Tamil", "catalogued"),
    ("tevaram-selection", "Tevaram selection", "Nayanars", "Tamil", "catalogued"),
]


def main() -> None:
    records = []
    for slug, title, author, language, status in WORKS:
        records.append(
            {
                "id": f"work.{slug}",
                "slug": slug,
                "title": title,
                "author": author,
                "original_language": language,
                "publication_status": status,
                "passages_included": status == "phase1_published",
                "rights_note": (
                    "Phase 1 published from a CC0/public-domain edition."
                    if status == "phase1_published"
                    else "Bibliographic catalog entry only. No passages imported until an authorized edition is registered."
                ),
            }
        )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"works": records, "count": len(records)}, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(records)} catalog works to {OUT}")


if __name__ == "__main__":
    main()
