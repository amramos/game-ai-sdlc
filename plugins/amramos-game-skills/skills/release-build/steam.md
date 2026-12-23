# Steam

**This page follows Steam's documentation and hasn't been tried on a real game yet.** Say so to the owner the first
time, and check each step against [Uploading to Steam](https://partner.steamgames.com/doc/sdk/uploading) as you go.
Where they differ, Steam is right: tell the owner, so this page gets corrected.

The build goes from this computer to a **test branch** on Steam. The owner then makes it public on Steam's website: no
script can do that for the default branch, the one players get.

## The first time

Tell the owner what it takes before they start: a fee of about 100 US dollars per game, a store page that has to be
public as *Coming soon* for at least two weeks before the release, and Valve's reviews of the page (they say three to
five working days) and of the build. [Releasing on Steam](https://partner.steamgames.com/doc/store/releasing) has the
current rules.

**The owner,** because it's their account and their money:

1. joins Steamworks and gets the game its app ID, with a depot for each platform (the set of files that platform gets);
2. makes a second Steam account only for uploads, with two permissions on this app: *Edit App Metadata* and
   *Publish App Changes To Steam*;
3. adds a branch named `playtest` in the app's settings, with a password if testers shouldn't share it;
4. signs in once on this computer by running `steamcmd +login <upload account>` and typing the password and the Steam
   Guard code there. Later uploads use the saved sign-in, so no password reaches you.

**You:**

1. install `steamcmd` if it's missing, with their yes. It comes from Valve;
2. write the build script, `tools/steam/app_build.vdf`: the app ID, each depot with the folder of its platform's
   build, and `SetLive` naming `playtest`. The IDs aren't secret; the saved sign-in is, so it never goes into the
   repository.

## Every upload

1. **Build the commit that's shipping,** in a clean checkout: the one the owner approved for a release, or the branch's
   for a test. For a release, set the version in that checkout first (`tools/ci/version.py` in a Godot project). Export
   it with the project's own export command, and unpack a Mac build that comes as a zip, so players get the `.app`.
   Start the build for this computer, and check that the dev mode isn't in it.
2. **Try the script without uploading,** with its preview option, and read which files it would send. No saves, keys,
   source files or debug files.
3. **Upload:** `steamcmd +login <upload account> +run_app_build <full path to app_build.vdf> +quit`, with the version
   as the build's description. If it asks for a password, stop: the owner signs in again.
4. **Test it from Steam.** The owner picks the branch in the game's *Properties → Game Versions & Betas*, and plays the
   build that Steam installs.
5. **To release it,** the owner sets that build live on the default branch in App Admin, under Builds. Give them the
   build's number. For the game's first release that isn't enough: once Valve's reviews have passed, the owner also goes
   through *Release App* there.
6. **When it's out, tag the commit** `steam-v0.4.0`, so the next Steam release knows what has already shipped. In step
   1 of *A release*, compare with the newest of those. That name doesn't start the itch.io workflow; check that in an
   older project.

Uploading from CI needs that saved sign-in stored as a secret. Suggest it only once this works by hand.
