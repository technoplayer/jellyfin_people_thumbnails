This works around the Jellyfin issue where you get missing thumbnails for people on pre-existing media.

You need to supply the script with your Jellyfin API key (create one if you need to) and, if it's not local, the URL. For example:

  python main.py --api-key abcdef123456 --url http://192.168.1.2:8096

If you want to check that your API is working, and the script is talking to Jellyfin, add the --dry-run flag.

Once you have run this for real, you will need to run the Scheduled Task - Refresh People, for Jellyfin to pick up and display the changes.

As a final note, although I have complete confidence in this script, please backup your Jellyfin metadata before making any automated changes to you data.
