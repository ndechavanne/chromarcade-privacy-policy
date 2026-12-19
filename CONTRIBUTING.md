# Updating ChromArcade policies and support

Edit the ten translations in [policies.json](policies.json). Keep the shared contact and operator fields current. For policy revisions, update the shared date and each translated date.

Run these commands from the repository root with Python 3.

```sh
python3 render_policies.py
python3 render_policies.py --check
```

The first command writes the ten `PrivacyPolicy.<locale>.txt` files here. The second checks their contents against the source without changing them. Review the translations and commit the source and generated files together.

Edit [English support](Support.en.txt) and [French support](Support.fr.txt) directly. Check the [language index](README.md) whenever the contact, game list or available languages change. Keep published filenames stable so existing links continue to work.
