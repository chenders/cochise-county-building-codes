#!/usr/bin/env python3
"""Remove emoji characters from the markdown document."""

import re

def remove_emojis(text):
    """Remove emoji characters from text."""
    # Emoji pattern - matches most emoji characters
    emoji_pattern = re.compile(
        "["
        u"\U0001F600-\U0001F64F"  # emoticons
        u"\U0001F300-\U0001F5FF"  # symbols & pictographs
        u"\U0001F680-\U0001F6FF"  # transport & map symbols
        u"\U0001F1E0-\U0001F1FF"  # flags (iOS)
        u"\U00002702-\U000027B0"
        u"\U000024C2-\U0001F251"
        u"\U0001F900-\U0001F9FF"  # supplemental symbols
        u"\U00002600-\U000026FF"  # misc symbols (includes ⚠️)
        u"\U0000FE00-\U0000FE0F"  # variation selectors
        "]+",
        flags=re.UNICODE
    )

    return emoji_pattern.sub('', text)

def main():
    """Remove emojis from the main document."""
    print("Reading document...")

    with open('Cochise_County_Building_Code_2015_IBC.md', 'r', encoding='utf-8') as f:
        content = f.read()

    print(f"Original size: {len(content):,} characters")

    # Remove emojis
    clean_content = remove_emojis(content)

    print(f"After removing emojis: {len(clean_content):,} characters")
    print(f"Removed: {len(content) - len(clean_content)} characters")

    # Also fix the header that had emoji
    clean_content = clean_content.replace('⚠️ IMPORTANT DISCLAIMERS', 'IMPORTANT DISCLAIMERS')
    clean_content = clean_content.replace('🚰 Water', 'Water')
    clean_content = clean_content.replace('⚡ Electrical', 'Electrical')
    clean_content = clean_content.replace('🏗️ Structural', 'Structural')
    clean_content = clean_content.replace('🔥 Fire', 'Fire')
    clean_content = clean_content.replace('🏊 Swimming', 'Swimming')

    # Save clean version
    with open('Cochise_County_Building_Code_2015_IBC_clean.md', 'w', encoding='utf-8') as f:
        f.write(clean_content)

    print("\n✓ Clean version saved to: Cochise_County_Building_Code_2015_IBC_clean.md")

if __name__ == "__main__":
    main()
