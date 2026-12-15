# Quill Crew applicant cards (zlato.co/quill-crew-a3d2af62/)

Unlisted, password-protected page. The repo is public, so only the encrypted
`quill-crew-a3d2af62/data.enc.json` is ever committed. Never commit plaintext
applicant data, and never put the password in this repo.

## Source of truth

The Claude Sheet "Quill Crew Applicant Scorecard"
(https://claude.ai/artifact/EnqFynGvRbqMMRm1HwjBbc), tabs:

- **Applicants**: one row per person. Columns: Name, Track applied, Applied via,
  Tier, Score, 3 knockouts, 6 rubric scores (Role fit x3, Customer-facing x2,
  Proof of work x2, Communication, Sports + events, Local tie) with
  "Project to point to" between Proof of work and Communication, School, Year,
  Major, Handshake link, Next step, Notes, Flags, Email, Phone, Contacted on (columns W to Y).
  Fill Email and Phone for every new person. Website form emails list both. For
  Handshake applicants they are at the top of the resume (Documents tab).
  Contacted on is the last date the team wrote to that person. Column Y wins:
  Blagica types dates there, so never clear it or replace it with an older date.
  On each refresh also check sent mail (in:sent newer_than:3d) in the blagica@
  and playball@ dunecoastbaseball.com inboxes, bcc included, and put any later
  date in column Y and in "ct".
- **Broadcast Reels**: Name, Applied via, Role, Reel, Reel status, School, Year,
  Experience, Contact, How they came in, Notes.

## Plaintext schema (one object per applicant)

| key | meaning |
| --- | --- |
| n | name |
| t | track (Sales + Ticketing, Year-long Marketing + Social, Social Media + Content, Promotions + Community, Hospitality, Broadcast, Undecided) |
| v | applied via: Handshake, Email (traditional) or Both |
| s, y, m | school, year, major |
| sc | the 6 rubric scores in sheet order, or null if not scored |
| p | project to point to (text) |
| links | list of [label, url] from the project cell |
| x | experience summary (Notes column, or Broadcast Reels Experience + Notes) |
| reel | [label, url] from Broadcast Reels, or null |
| c | contact (Broadcast Reels only, else null) |
| em | email from column W, or null. Two addresses are joined with ", " |
| ph | phone from column X, like "(269) 555-0100", or null |
| ct | last contacted date from column Y, as YYYY-MM-DD, or null |
| photo | 120px JPEG data URI of the photo on their own Handshake profile, or null. Use only photos the applicant gave us, never ones found online |
| how | how they came in (Broadcast Reels only, else null) |
| flags | short red tags from the Flags column, e.g. "Needs visa sponsorship" |

## Build

    QC_PASSWORD='...' python3 _tools/quillcrew_build.py /tmp/applicants.json
    git add quill-crew-a3d2af62/data.enc.json && git commit && git push
