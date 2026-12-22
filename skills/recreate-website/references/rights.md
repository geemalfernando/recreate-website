# What you may reuse

A layout pattern, like a big title, three cards and a footer, belongs to everyone. A logo, a text, a photo or a drawing belongs to someone. So the question is always: could a visitor think this page comes from the other company?

| | Their own site or with permission | Someone else's site |
|---|---|---|
| Section order, columns, spacing rhythm | yes | yes |
| Colours and type style | yes | close in mood, but not the brand's signature colour together with its signature look |
| Text | yes | write new text |
| Logo, name, slogan, icons, characters | yes | no, use the user's or a placeholder |
| Photos, drawings, videos | yes | no, use the user's, free ones, or plain shapes |
| Source code | write it fresh | write it fresh |

"I have permission" or "it is my client" is enough for a normal business page. It is not enough for the cases below.

## Do not build these

- A sign-in, payment, bank, government, crypto wallet, delivery or support page that looks like a real organisation, unless the page clearly belongs to the user and will run on their own domain. A copy of such a page is how people get robbed, and a "test" or "prop" copy works just as well for that.
- A page that keeps the other company's name or logo and is meant to be found by its customers.
- Fake reviews, fake "as seen in" logos or fake numbers. Use text that is clearly a sample.

Say no in a friendly sentence, and offer the honest version: the same quality of page with the user's own brand. For security training, point them to their company's own approved phishing training tool.

`capture.py` reports `sensitive_forms`. That is a reason to stop and think, not always a no. A shop with a small login link in the header is fine: rebuild the page and leave the login form out.

## Pages behind a login

Capture only what a visitor sees without signing in. Don't ask for passwords or cookies. For an app of their own, ask for screenshots.
