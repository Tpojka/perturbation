"""Perturbation: one browser toolbar lamp for every coding agent on this machine, with optional desktop
notifications. Red while any agent works, amber when one needs you, green when all of them are free."""

__version__ = "1.3.2"

NAME = "Perturbation"
HOST_NAME = "com.tpojka.perturbation"
# Fixed by the "key" in extension/manifest.json: the copy loaded unpacked from the repository.
EXTENSION_ID = "jbibmafopagpblieglanmabkegglkpgo"
# The Chrome Web Store's copy, whose ID the store assigned at its first upload.
STORE_EXTENSION_ID = "paljjiahmjdecmamlpbhnhgmmegoildo"
# The native host accepts these two extensions and no other.
EXTENSION_IDS = (EXTENSION_ID, STORE_EXTENSION_ID)
STORE_URL = f"https://chromewebstore.google.com/detail/perturbation/{STORE_EXTENSION_ID}"
