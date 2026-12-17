# The question box

One small table and one function, shared by every Puppet Network website that takes questions. It isn't switched on yet. Until it is, the websites send people to the YouTube live chat instead.

To switch it on: run the migration and deploy `tpn-ask` (without the login check, because it does its own) in a Supabase project, set a secret called `TPN_ASK_KEY`, put the function's address in `BOX` at the top of `site/site.js` and in `web_questions` in `settings.json`, and put the same key in the show's `.env` as `SHOW_WEB_KEY`.

Questions are deleted after a day. It keeps a first name, the question and a one-way fingerprint for the cooldown. It never keeps an address.
