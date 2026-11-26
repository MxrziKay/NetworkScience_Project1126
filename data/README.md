# Dataset directory

Do not commit `twitch.zip` without confirming the dataset redistribution terms.

1. Obtain the **Twitch Social Networks** `twitch.zip` from https://snap.stanford.edu/data/twitch-social-networks.html.
2. Put the original unmodified file at `data/twitch.zip`.
3. Run `python src/run_project.py --zip data/twitch.zip --output .` at the repository root.
4. All graph node identifiers in the CSV edge files refer to the user-table `new_id` field.

The analysis uses a May 2018 mutual-friendship snapshot and deliberately avoids republishing source-level user IDs.
