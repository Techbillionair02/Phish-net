# phishnet/rules.py - gentler scoring tuned for Outlook COM exports
ALLOW_DOMAINS = {
    "microsoft.com", "outlook.com", "steamcommunity.com", "steampowered.com",
    "reddit.com", "redditmail.com", "gmail.com", "google.com"
}

def score_features(feats: dict) -> dict:
    score = 0.0
    reasons = []

    fd = feats.get("from_domain")
    rd = feats.get("reply_to_domain")

    # from/reply mismatch
    if rd and fd and rd != fd:
        score += 2.5
        reasons.append(f"Reply-To domain ({rd}) != From domain ({fd})")

    # lookalike domain detection
    sim = feats.get("domain_similarity", 0.0)
    if fd and rd and 0.78 <= sim < 0.98 and fd != rd:
        score += 1.8
        reasons.append(f"Lookalike domain detected (sim={sim:.2f})")

    # DKIM: use Authentication-Results if present, otherwise treat missing as weak signal
    if feats.get("auth_dkim"):
        if feats["auth_dkim"] != "pass":
            score += 2.0
            reasons.append(f"DKIM auth result: {feats['auth_dkim']}")
    else:
        # missing DKIM header can be ambiguous when using Outlook COM exports
        score += 0.2
        reasons.append("Missing DKIM-Signature (may be absent in client exports)")

    # DMARC
    if feats.get("auth_dmarc"):
        if feats["auth_dmarc"] not in ("pass", "bestguess", "none"):
            score += 1.8
            reasons.append(f"DMARC result: {feats['auth_dmarc']}")

    # SPF
    spf = feats.get("spf_result")
    if spf:
        if spf != "pass":
            score += 1.0
            reasons.append(f"SPF result: {spf}")
    else:
        score += 0.2
        reasons.append("Missing Received-SPF header (client exports may omit)")

    # Suspicious subject
    if feats.get("suspicious_subject"):
        score += 0.9
        reasons.append("Suspicious subject keywords detected")

    # Use the capped URL count for scoring (less noisy)
    u = feats.get("url_count_for_scoring", feats.get("url_count", 0))
    if u >= 3:
        score += 2.0
        reasons.append(f"High external URL count: {u}")
    elif u == 2:
        score += 1.0
        reasons.append("Two external URLs present")
    elif u == 1:
        score += 0.3

    # Short subject + long body
    if feats.get("subject_len", 0) <= 3 and feats.get("body_len", 0) > 200:
        score += 0.3
        reasons.append("Short subject with long body")

    # Low Received hops
    if feats.get("received_count", 0) <= 1:
        score += 0.2

    # Allowlist deduction
    if fd:
        if any(fd.endswith(d) for d in ALLOW_DOMAINS):
            score = max(0.0, score - 1.2)
            reasons.append(f"Known sender domain {fd} (allowlist deduction)")

    # Final thresholds
    if score >= 6.5:
        label = "PHISHING"
    elif score >= 3.0:
        label = "SUSPICIOUS"
    else:
        label = "SAFE"

    return {"score": round(score, 2), "label": label, "reasons": reasons}


