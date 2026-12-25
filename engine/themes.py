"""Occasion presets, visual theme palettes, platform specs, and smart captions."""

from typing import Dict, List, Any

THEMES: Dict[str, Dict[str, Any]] = {
    "midnight_gold": {
        "name": "Midnight Gold",
        "description": "Deep navy with champagne gold accents",
        "bg_dark": (11, 15, 25),
        "bg_glow": (28, 38, 64),
        "accent": (218, 178, 92),
        "accent_light": (242, 217, 152),
        "accent_dim": (150, 120, 62),
        "text_primary": (248, 244, 234),
        "text_muted": (182, 186, 198),
        "polaroid_bg": (250, 248, 242),
        "polaroid_text": (55, 50, 44),
        "preview": ["#0B0F19", "#DAB25C", "#F8F4EA"],
    },
    "ivory_classic": {
        "name": "Ivory Classic",
        "description": "Warm editorial cream with espresso & bronze",
        "bg_dark": (244, 238, 228),
        "bg_glow": (255, 252, 246),
        "accent": (146, 108, 62),
        "accent_light": (106, 74, 38),
        "accent_dim": (196, 172, 138),
        "text_primary": (34, 29, 25),
        "text_muted": (96, 86, 76),
        "polaroid_bg": (255, 254, 251),
        "polaroid_text": (45, 38, 32),
        "preview": ["#F4EEE4", "#926C3E", "#221D19"],
    },
    "royal_indigo": {
        "name": "Royal Indigo",
        "description": "Vibrant deep indigo with silver & electric violet",
        "bg_dark": (14, 13, 36),
        "bg_glow": (42, 34, 92),
        "accent": (167, 139, 250),
        "accent_light": (221, 214, 254),
        "accent_dim": (109, 88, 175),
        "text_primary": (246, 245, 255),
        "text_muted": (180, 178, 212),
        "polaroid_bg": (250, 249, 255),
        "polaroid_text": (38, 34, 62),
        "preview": ["#0E0D24", "#A78BFA", "#F6F5FF"],
    },
    "sunset_coral": {
        "name": "Sunset Coral",
        "description": "Rich plum dusk with warm coral & peach",
        "bg_dark": (28, 16, 24),
        "bg_glow": (72, 32, 42),
        "accent": (245, 138, 108),
        "accent_light": (255, 198, 172),
        "accent_dim": (168, 92, 74),
        "text_primary": (255, 246, 240),
        "text_muted": (212, 184, 182),
        "polaroid_bg": (255, 249, 245),
        "polaroid_text": (58, 34, 38),
        "preview": ["#1C1018", "#F58A6C", "#FFF6F0"],
    },
    "emerald_gala": {
        "name": "Emerald Gala",
        "description": "Deep forest emerald with satin champagne",
        "bg_dark": (9, 24, 21),
        "bg_glow": (22, 58, 49),
        "accent": (212, 184, 122),
        "accent_light": (240, 222, 176),
        "accent_dim": (122, 118, 86),
        "text_primary": (244, 248, 244),
        "text_muted": (176, 198, 190),
        "polaroid_bg": (248, 250, 247),
        "polaroid_text": (28, 46, 40),
        "preview": ["#091815", "#D4B87A", "#F4F8F4"],
    },
}

OCCASIONS: Dict[str, Dict[str, Any]] = {
    "convocation": {
        "label": "Convocation / Graduation",
        "icon": "🎓",
        "default_theme": "midnight_gold",
        "default_eyebrow": "CLASS OF 2026",
        "default_title": "10th Convocation",
        "default_subtitle": "A chapter closed, a new journey begins.",
        "default_tone": "celebratory",
        "chapters": ["THE BIG DAY", "THE MILESTONE", "THE SQUAD", "CANDID MOMENTS"],
        "hashtags": ["#Convocation", "#GraduationDay", "#ClassOf2026", "#Milestone", "#NewChapter"],
    },
    "wedding": {
        "label": "Wedding / Engagement",
        "icon": "💍",
        "default_theme": "ivory_classic",
        "default_eyebrow": "SAVE THE MEMORY",
        "default_title": "Forever Begins",
        "default_subtitle": "Two hearts, one unforgettable celebration.",
        "default_tone": "celebratory",
        "chapters": ["THE BEGINNING", "THE CEREMONY", "LOVED ONES", "JOYFUL MOMENTS"],
        "hashtags": ["#WeddingDay", "#ForeverBegins", "#LoveStory", "#Celebration", "#TogetherForever"],
    },
    "birthday": {
        "label": "Birthday Party",
        "icon": "🎂",
        "default_theme": "sunset_coral",
        "default_eyebrow": "BIRTHDAY HIGHLIGHTS",
        "default_title": "Another Year Brighter",
        "default_subtitle": "Good vibes, great friends, unforgettable night.",
        "default_tone": "fun",
        "chapters": ["THE VIBE", "BEST MOMENTS", "THE CREW", "CHEERS TO MORE"],
        "hashtags": ["#BirthdayVibes", "#Celebration", "#CheersToAnotherYear", "#GoodTimes", "#Memories"],
    },
    "travel": {
        "label": "Travel & Trip",
        "icon": "✈️",
        "default_theme": "emerald_gala",
        "default_eyebrow": "TRIP RECAP",
        "default_title": "Wander & Wonder",
        "default_subtitle": "Collecting moments, not things.",
        "default_tone": "fun",
        "chapters": ["DEPARTURE", "THE VIEWS", "ADVENTURES", "UNTIL NEXT TIME"],
        "hashtags": ["#TravelDiaries", "#TripRecap", "#Wanderlust", "#TravelMemories", "#Explore"],
    },
    "corporate": {
        "label": "Corporate / Summit",
        "icon": "💼",
        "default_theme": "midnight_gold",
        "default_eyebrow": "EVENT HIGHLIGHTS",
        "default_title": "Annual Summit 2026",
        "default_subtitle": "Insights, collaboration, and forward momentum.",
        "default_tone": "formal",
        "chapters": ["KEYNOTE", "ON STAGE", "TEAMWORK", "TAKEAWAYS"],
        "hashtags": ["#Leadership", "#EventRecap", "#Teamwork", "#Innovation", "#Networking"],
    },
    "farewell": {
        "label": "Farewell / Reunion",
        "icon": "🥂",
        "default_theme": "royal_indigo",
        "default_eyebrow": "FAREWELL MEMORIES",
        "default_title": "Until We Meet Again",
        "default_subtitle": "Thank you for the laughs and lifelong bonds.",
        "default_tone": "celebratory",
        "chapters": ["THROWBACKS", "THE TEAM", "FINAL TOAST", "FOREVER GRATEFUL"],
        "hashtags": ["#Farewell", "#Goodbyes", "#ForeverGrateful", "#Reunion", "#Memories"],
    },
    "festival": {
        "label": "Festival / Party",
        "icon": "✨",
        "default_theme": "sunset_coral",
        "default_eyebrow": "FESTIVE RECAP",
        "default_title": "Lights & Laughter",
        "default_subtitle": "Celebrating joy together.",
        "default_tone": "fun",
        "chapters": ["DECOR & LIGHTS", "CELEBRATIONS", "TOGETHERNESS", "SPARKLE"],
        "hashtags": ["#FestiveVibes", "#Celebration", "#Joy", "#Tradition", "#GoodVibes"],
    },
    "custom": {
        "label": "Custom Event",
        "icon": "🎨",
        "default_theme": "midnight_gold",
        "default_eyebrow": "HIGHLIGHT REEL",
        "default_title": "Memorable Moments",
        "default_subtitle": "Captured and curated to share.",
        "default_tone": "celebratory",
        "chapters": ["THE START", "HIGHLIGHTS", "PEOPLE", "MEMORIES"],
        "hashtags": ["#Highlights", "#Memories", "#Moments", "#Recap", "#Share"],
    },
}

OUTPUT_SPECS: Dict[str, Dict[str, Any]] = {
    "instagram_reel": {
        "label": "Instagram Reel",
        "platform": "Instagram",
        "kind": "video",
        "ratio": "9:16",
        "size": "1080×1920",
        "desc": "Vertical animated highlight reel with photo motion & video clips",
    },
    "instagram_feed": {
        "label": "Instagram Feed Collage",
        "platform": "Instagram",
        "kind": "image",
        "ratio": "4:5",
        "size": "1080×1350",
        "desc": "Editorial multi-photo hero collage for feed posts",
    },
    "instagram_carousel": {
        "label": "Instagram 5-Slide Carousel",
        "platform": "Instagram",
        "kind": "carousel",
        "ratio": "4:5",
        "size": "1080×1350 ×5",
        "desc": "Ready-to-swipe storytelling deck with cover & finale",
    },
    "linkedin_banner": {
        "label": "LinkedIn Formal Banner",
        "platform": "LinkedIn",
        "kind": "image",
        "ratio": "16:9",
        "size": "1920×1080",
        "desc": "Executive split-layout announcement graphic",
    },
    "linkedin_video": {
        "label": "LinkedIn / YouTube Video",
        "platform": "LinkedIn / YouTube",
        "kind": "video",
        "ratio": "16:9",
        "size": "1920×1080",
        "desc": "Widescreen polished recap video",
    },
    "x_post": {
        "label": "X (Twitter) Post Card",
        "platform": "X",
        "kind": "image",
        "ratio": "16:9",
        "size": "1600×900",
        "desc": "High-contrast 3-frame showcase optimized for X feed",
    },
    "snapchat_snap": {
        "label": "Snapchat / Story Polaroids",
        "platform": "Snapchat / Stories",
        "kind": "image",
        "ratio": "9:16",
        "size": "1080×1920",
        "desc": "Scattered Polaroid vertical layout with gold tape accents",
    },
    "facebook_mosaic": {
        "label": "Facebook Album Poster",
        "platform": "Facebook",
        "kind": "image",
        "ratio": "3:4",
        "size": "1800×2400",
        "desc": "12-photo gallery mosaic poster for albums & printing",
    },
}


def generate_captions(
    occasion_key: str,
    title: str,
    subtitle: str,
    organization: str,
    person_name: str,
    date_text: str,
    tone: str,
) -> Dict[str, Any]:
    occ = OCCASIONS.get(occasion_key, OCCASIONS["custom"])
    org_part = f" at {organization}" if organization else ""
    date_part = f" ({date_text})" if date_text else ""
    by_part = f" — {person_name}" if person_name else ""
    tags = list(occ["hashtags"])
    if organization:
        clean_org = "".join(ch for ch in organization.title() if ch.isalnum())
        if clean_org:
            tags.insert(0, f"#{clean_org}")
    tag_str = " ".join(tags[:7])

    ig_open = {
        "formal": f"Honored to celebrate {title}{org_part}{date_part}.",
        "fun": f"Still not over {title}{org_part}! {occ['icon']}",
        "minimal": f"{title}{org_part}.",
        "celebratory": f"What an unforgettable {title}{org_part}! {occ['icon']}",
    }.get(tone, f"What an unforgettable {title}{org_part}!")

    linkedin = (
        f"I am pleased to share highlights from {title}{org_part}{date_part}.\n\n"
        f"{subtitle}\n\n"
        f"Grateful to everyone — mentors, colleagues, friends, and family — who contributed to this milestone and made it truly memorable{by_part}.\n\n"
        f"{tag_str}"
    )

    instagram = (
        f"{ig_open}\n\n"
        f"{subtitle}\n\n"
        f"Swipe through for the favorite frames and moments that made it all worth it. ✨\n\n"
        f"{tag_str}"
    )

    x_post = (
        f"{title}{org_part}{date_part} {occ['icon']}\n"
        f"{subtitle}\n"
        f"Favorite moments in one frame. {' '.join(tags[:3])}"
    )
    if len(x_post) > 275:
        x_post = x_post[:272] + "..."

    snapchat = f"{title}{org_part} {occ['icon']} • core memory unlocked ✨"

    facebook = (
        f"{title}{org_part}{date_part}\n\n"
        f"{subtitle}\n\n"
        f"Sharing a curated collection of photos and videos from such a special day. "
        f"Thank you to everyone who joined, supported, and celebrated along the way! ❤️\n\n"
        f"{tag_str}"
    )

    return {
        "instagram": instagram,
        "linkedin": linkedin,
        "x": x_post,
        "snapchat": snapchat,
        "facebook": facebook,
        "hashtags": tags,
    }
