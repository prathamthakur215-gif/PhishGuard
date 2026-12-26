from urllib.parse import urlparse
import ipaddress
import re


def extract_url_features(url):

    # ==========================================
    # 1. CLEAN INPUT
    # ==========================================

    url = url.strip()

    # User MUST provide the complete URL.
    if not url.startswith(("http://", "https://")):
        raise ValueError(
            "Please enter the complete URL including http:// or https://"
        )

    # We parse the ORIGINAL URL.
    # Nothing is added or changed.
    parsed = urlparse(url)

    domain = parsed.hostname

    if not domain:
        raise ValueError("Invalid URL.")


    # ==========================================
    # 2. BASIC FEATURES
    # ==========================================

    url_length = len(url)
    domain_length = len(domain)


    # ==========================================
    # 3. DOMAIN IS IP?
    # ==========================================

    try:
        ipaddress.ip_address(domain)
        is_domain_ip = 1

    except ValueError:
        is_domain_ip = 0


    # ==========================================
    # 4. TLD
    # ==========================================

    domain_parts = domain.split(".")

    if len(domain_parts) > 1:
        tld = domain_parts[-1]
    else:
        tld = ""

    tld_length = len(tld)


    # ==========================================
    # 5. SUBDOMAINS
    # ==========================================

    if is_domain_ip:

        no_of_subdomains = 0

    else:

        no_of_subdomains = max(
            len(domain_parts) - 2,
            0
        )


    # ==========================================
    # 6. OBFUSCATION
    # ==========================================

    obfuscated_chars = re.findall(
        r"%[0-9A-Fa-f]{2}",
        url
    )

    no_of_obfuscated_chars = len(
        obfuscated_chars
    )

    has_obfuscation = int(
        no_of_obfuscated_chars > 0
    )

    obfuscation_ratio = (
        no_of_obfuscated_chars / url_length
        if url_length > 0
        else 0
    )


    # ==========================================
    # 7. LETTERS
    # ==========================================

    no_of_letters = sum(
        character.isalpha()
        for character in url
    )

    letter_ratio = (
        no_of_letters / url_length
        if url_length > 0
        else 0
    )


    # ==========================================
    # 8. DIGITS
    # ==========================================

    no_of_digits = sum(
        character.isdigit()
        for character in url
    )

    digit_ratio = (
        no_of_digits / url_length
        if url_length > 0
        else 0
    )


    # ==========================================
    # 9. SPECIAL CHARACTERS
    # ==========================================

    no_of_equals = url.count("=")

    no_of_qmarks = url.count("?")

    no_of_ampersands = url.count("&")

    other_special_chars = sum(
        not character.isalnum()
        and character not in "=?&"
        for character in url
    )

    special_char_ratio = (
        other_special_chars / url_length
        if url_length > 0
        else 0
    )


    # ==========================================
    # 10. HTTPS
    # ==========================================

    # IMPORTANT:
    # We use exactly what the user entered.
    # We NEVER assume HTTPS.

    is_https = int(
        parsed.scheme.lower() == "https"
    )


    # ==========================================
    # 11. RETURN MODEL FEATURES
    # ==========================================

    features = {

        "URLLength":
            url_length,

        "DomainLength":
            domain_length,

        "IsDomainIP":
            is_domain_ip,

        "TLDLength":
            tld_length,

        "NoOfSubDomain":
            no_of_subdomains,

        "HasObfuscation":
            has_obfuscation,

        "NoOfObfuscatedChar":
            no_of_obfuscated_chars,

        "ObfuscationRatio":
            obfuscation_ratio,

        "NoOfLettersInURL":
            no_of_letters,

        "LetterRatioInURL":
            letter_ratio,

        # Original dataset spelling
        "NoOfDegitsInURL":
            no_of_digits,

        "DegitRatioInURL":
            digit_ratio,

        "NoOfEqualsInURL":
            no_of_equals,

        "NoOfQMarkInURL":
            no_of_qmarks,

        "NoOfAmpersandInURL":
            no_of_ampersands,

        "NoOfOtherSpecialCharsInURL":
            other_special_chars,

        # Original dataset spelling
        "SpacialCharRatioInURL":
            special_char_ratio,

        "IsHTTPS":
            is_https
    }

    return features