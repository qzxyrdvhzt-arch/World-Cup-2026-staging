# Legal Documents — Copa 2026

This directory holds the public-facing legal documents for the Copa 2026 site. They are written for a **personal editorial blog**, not a commercial entity. See [`memory/wc2026_personal_blog_posture.md`](../../../Library/Application%20Support/Claude/.../memory) for the strategy decision that scoped these docs.

## What's here

| File | Purpose | Compliance scope |
|------|---------|-------------------|
| [`privacy.html`](privacy.html) | Privacy Policy — what we collect, why, your rights | GDPR, UK-GDPR, CCPA/CPRA, COPPA |
| [`cookies.html`](cookies.html) | Cookie Notice — per-category breakdown + how to manage consent | ePrivacy Directive, GDPR Article 7 consent, AdSense/Ezoic disclosures |
| [`README.md`](README.md) | This file — substitution checklist + scope notes | — |

## What's *not* here, and why

The standard "four-document" stack would also include Terms of Use and a DMCA Notice. Both were intentionally **not** drafted. The reasoning:

**No Terms of Use** because there's nothing to contract over. The site has no accounts, no transactions, no user-generated content, and no service being purchased. A Terms of Use would manufacture a legal artifact disclaiming liability for exposures that don't exist. The footer disclaimer line ("Independent editorial project. No affiliation with FIFA or any federation. Provided as-is for personal interest, not commercial purpose.") covers the same surface honestly.

**No DMCA designated-agent registration** because the safe-harbor regime exists for sites hosting third-party content (YouTube, Reddit, etc.). The author of every page on Copa 2026 is one person. Infringement claims can be received and acted on through the contact email — no $6/yr USCO designated-agent paperwork required.

If the site grows past tournament-window scope (e.g., adds comments, user submissions, or commercial transactions), both documents will need to be added. Track that as a separate workstream.

## Substitution checklist — placeholders to fill in before launch

The documents contain five distinct bracketed placeholder markers (one of which appears in two combined forms). **All must be replaced with real values before the documents are linked from the live site.** A document that goes live with `[CONTACT EMAIL]` literally in the body is worse than no document at all — it signals the rest is unreviewed.

| Marker | What it represents | Example value | Used in |
|--------|--------------------|---------------|---------|
| `[EFFECTIVE DATE]` | The date the documents go live, in plain English. Update whenever a substantive change ships. | `June 10, 2026` | `privacy.html` (header + version line), `cookies.html` (header + version line) |
| `[OPERATOR NAME]` | The legal entity or individual operating the site. If no LLC is formed, this is your legal name. | `Chloe Robinson` or `Detroit Sports LLC` | `privacy.html` §1, summary box, §12 (contact), footer (mailing line) |
| `[OPERATOR JURISDICTION]` | Where the operator is based, used in the "we are an individual based in ___" line. Aligns with where the operator pays taxes / has primary residence. | `the State of Michigan, USA` | `privacy.html` §1 |
| `[CONTACT EMAIL]` | The single inbox for data-rights requests, privacy questions, copyright concerns, and security reports. Convention: `admin@<domain>` (set 2026-05-25). Personal email works as a fallback only if the domain isn't live yet. | `admin@copa26.news` | `privacy.html` §7, §8, §9, §10, §12, summary box, footer copyright line; `cookies.html` Contact section, footer copyright line |
| `[MAILING ADDRESS]` | A physical postal address for the operator. **Required under GDPR for any data controller** — cannot be a P.O. Box alone. A privacy mailbox service (Earth Class Mail, iPostal1, UPS Store) at ~$10-25/mo is the standard solution for not publishing a home address. | `123 Main St, Detroit, MI 48201, USA` | `privacy.html` §1, §12, footer mailing line |
| `[OPERATOR NAME], [MAILING ADDRESS]` | The combined form for the footer mailing line — substitute both at once. | `Chloe Robinson, c/o iPostal1, 123 Main St, Detroit, MI 48201, USA` | `privacy.html` §12 footer |

### Substitution command (Unix sed)

When you have decided values, this one-pass swap updates both documents at once. Run from the repo root:

```bash
# Adjust the right-hand sides to your real values, then run:
sed -i '' \
  -e 's/\[EFFECTIVE DATE\]/June 10, 2026/g' \
  -e 's/\[OPERATOR NAME\]/Chloe Robinson/g' \
  -e 's/\[OPERATOR JURISDICTION\]/the State of Michigan, USA/g' \
  -e 's/\[CONTACT EMAIL\]/admin@copa26.news/g' \
  -e 's/\[MAILING ADDRESS\]/c\/o iPostal1, 123 Main St, Detroit, MI 48201, USA/g' \
  legal/privacy.html legal/cookies.html
```

The `-i ''` form is for macOS/BSD `sed`. On Linux, drop the `''` and use `sed -i -e ...`.

## Compliance scope — what these documents cover

**Covered in full:**

- **EU General Data Protection Regulation (GDPR)** — Articles 13 and 14 transparency disclosures, Article 6 lawful-basis statements, all eight data-subject rights, controller identification, supervisory-authority complaint route.
- **UK General Data Protection Regulation (UK-GDPR)** — same coverage as EU GDPR, with ICO referenced as the complaint authority.
- **California Consumer Privacy Act (CCPA), as amended by CPRA** — categories of personal information collected/disclosed, all five consumer rights, opt-out of sale/sharing, sensitive-PI handling (we collect none), non-discrimination commitment, Global Privacy Control honored.
- **Children's Online Privacy Protection Act (COPPA)** — site-not-directed-to-children disclaimer, age threshold (13 US, 16 EU-default), no knowing collection commitment, parent-contact route.
- **ePrivacy Directive (EU "Cookie Law") + GDPR Article 7** — consent before non-essential cookies fire, granular per-category consent, easy withdrawal, persistent record of consent (handled by the cookie banner once deployed).
- **Google AdSense Program Policies** — third-party cookie disclosure, IAB TCF 2.2 reference, EEA personalized-advertising consent path.
- **Ezoic Compliance Standards** — Ezoic's built-in CMP satisfies these natively if Ezoic is the chosen network.

**Covered minimally or not at all:**

- **LGPD (Brazil)**, **PIPEDA (Canada)**, **POPIA (South Africa)** — these documents reference the rights and obligations under GDPR/CCPA, which substantially overlap with most other major privacy regimes. If significant traffic from these jurisdictions materializes post-launch, the docs should be reviewed for jurisdiction-specific gaps.
- **ADA / WCAG 2.1 AA accessibility** — tracked as a separate workstream (Batch H and I in the WC CLAUDE.md backlog: dark mode + mobile responsive rebuild). No standalone accessibility statement document yet.
- **State-specific US consumer-protection statutes** (Massachusetts Chapter 93A, NJ Consumer Fraud Act, etc.) — not applicable because the site is non-commercial. If the site starts selling anything (merch, memberships, sponsorships) those laws come into scope and the docs need a Terms of Use plus targeted disclosures.

## Versioning convention

The documents carry a version number in the format `Version X.Y`:

- **Major version bump (X)** — substantive change to disclosures, scope, or user rights. Examples: adding a new data-collection vector, changing the legal basis for a processing activity, switching ad networks. Material changes require a 30-day in-site banner before they take effect.
- **Minor version bump (Y)** — clarification, typo fix, link refresh, or new third-party processor that doesn't change the user's rights or our practices.

Always update the `[EFFECTIVE DATE]` when the version bumps. Keep a changelog in this README (start a `## Changelog` section once v1.0 ships).

## Attorney-review recommendation

These documents are informed by widely-published patterns from real legal sources (FTC sample policies, IAPP guidance, ICO templates, EDPB guidance, the California AG's CCPA model notice). **They are not lawyer-reviewed.** For a tournament-window personal blog with no commercial transactions, the risk surface is small and the docs are defensible. Before any of the following events, get an attorney to review:

1. The site converts from non-commercial to commercial (merch, memberships, paid newsletters, sponsorships above a token threshold).
2. An LLC or corporation is formed to operate the site.
3. Traffic from any single jurisdiction exceeds ~10,000 unique visitors per month (regulators scale enforcement attention with reach).
4. A new user-facing feature is added that collects new categories of data (accounts, profiles, UGC, comments, file uploads).
5. The site continues operating past the tournament window (mid-July 2026) and becomes a permanent property.

A one-time review by qualified privacy counsel for a Michigan-based individual-operated blog typically runs $300-800. LegalZoom and similar services bundle this with LLC formation packages.

## Linked policies on third-party services

For reference, the third parties named in our documents have their own policies:

- [GitHub Privacy Statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement)
- [Google Privacy Policy](https://policies.google.com/privacy) + [How Google uses cookies](https://policies.google.com/technologies/cookies) + [AdSense Partner Sites](https://policies.google.com/technologies/partner-sites)
- [Ezoic Privacy Policy](https://www.ezoic.com/privacy-policy/)
- [Microsoft Privacy Statement](https://privacy.microsoft.com/en-us/privacystatement) + [Clarity cookies](https://learn.microsoft.com/en-us/clarity/setup-and-installation/cookie-list)
- [Cloudflare Privacy Policy](https://www.cloudflare.com/privacypolicy/)
- [ESPN Privacy Policy](https://disneyprivacycenter.com/privacy-policy-translations/english/)
- [Unsplash Privacy Policy](https://unsplash.com/privacy)

If we drop or add a third-party service, update both this list and the corresponding section in `privacy.html` §4.

## Pre-launch checklist

Before linking these documents from the live site footer:

- [ ] Decide on operator entity (individual or LLC) and update `[OPERATOR NAME]`
- [ ] Decide on operator jurisdiction and update `[OPERATOR JURISDICTION]`
- [ ] Set up the contact email (recommend domain-tied: `admin@copa26.news`) and update `[CONTACT EMAIL]`
- [ ] Set up a privacy mailbox service or use LLC registered-agent address and update `[MAILING ADDRESS]`
- [ ] Decide on effective date and update `[EFFECTIVE DATE]` (typically the day the site soft-launches)
- [ ] Run the `sed` substitution command above
- [ ] Read both documents end-to-end one more time to catch any missed substitutions
- [ ] Add footer links from the main `index.html` and team profile pages to `/legal/privacy.html` and `/legal/cookies.html`
- [ ] Confirm the cookie consent banner (Ezoic's CMP or a separate banner) is wired and honors the categories described in `cookies.html`
- [ ] Add a `<noindex>` or `<index>` decision per page — currently both documents are marked `index, follow` which is correct for documents you want findable
- [ ] Submit the updated sitemap to Google Search Console after launch
- [ ] Verify the documents render correctly at every viewport width

When all boxes are checked, the documents are launch-ready.
