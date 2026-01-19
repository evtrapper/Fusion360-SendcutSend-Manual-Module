SendCutSend Fusion 360 – Manual OAuth Fix (Launcher-Bypass)

This script fixes SendCutSend login in Fusion 360 when the built-in “Connect with SendCutSend” button that does not work for me on a windows 10 64 pro PC.
I tried running fusion360 & the Nlauncher app in admin mode, which did nothing. The steps below solve the problem manually.

The official add-in relies on a fusion360:// callback that often never reaches Fusion.
When that happens, login succeeds in the browser but Fusion stays stuck on the red Connect button.

This script manually completes the missing OAuth step.

⚠️ Using browser DevTools → Network is REQUIRED.
There is no “normal” flow when this bug is present.

What this script does

Uses SendCutSend’s own internal Fusion add-in code

Completes the OAuth exchange Fusion never receives

Stores tokens exactly where the SendCutSend add-in expects them

Makes the red “Connect with SendCutSend” button disappear after restart

No credentials are logged or modified beyond what the official add-in already does.

Requirements

Fusion 360 installed

SendCutSend Fusion add-in installed

A Chromium-based browser or Firefox

Ability to open Developer Tools → Network

How to run the script in Fusion 360
1️⃣ Download the script

Download the .py file from this repository and save it anywhere, for example:

C:\FusionScripts\SendCutSend_Manual_Auth.py


The script can live anywhere. Fusion does not require a special folder.

2️⃣ Open Fusion 360

Launch Fusion 360 and wait until it fully loads.

3️⃣ Open the Scripts panel

Go to the Utilities tab

Click Scripts and Add-Ins

Select the Scripts tab (NOT Add-Ins)

4️⃣ Add the script

Click Add (or +, depending on Fusion version)

Browse to the folder containing the .py file
⚠️ Select the folder, not the file

Click Select Folder

5️⃣ Run the script

Select the script

Click Run

A popup appears containing a SendCutSend OAuth authorize URL.

REQUIRED: Getting the OAuth redirect URL (Launcher-Bypass Method)

Because Fusion’s launcher callback is broken, you must capture the redirect manually.

1️⃣ Open SendCutSend in your browser

Go to:

https://app.sendcutsend.com

2️⃣ Open Developer Tools BEFORE clicking anything

This step is mandatory.

Chrome / Edge / Brave: F12 or Ctrl + Shift + I

Firefox: F12

Open the Network tab.

3️⃣ Enable request capture

Make sure Network recording is ON

(Optional but recommended) Check Preserve log

4️⃣ Paste the authorize URL and press Enter

Paste the authorize URL shown in Fusion into the browser address bar and press Enter.

5️⃣ Log in and click AUTHORIZE

Complete the SendCutSend login and authorization.

6️⃣ Capture the redirect request (THIS IS THE FIX)

In the Network tab:

Filter by callback or authorize

Look for a request similar to:

/v1/plugins/fusion/callback


or

/oauth/authorize


The full request URL will contain either:

code=XXXXXXXX


or

id=XXXXXXXX

7️⃣ Copy the FULL redirect URL

Right-click the request

Choose Copy → Copy link address

This is the URL Fusion never receives

8️⃣ Paste the redirect URL into Fusion

Return to Fusion and paste the copied URL into the script prompt.

You should see SUCCESS.

Final step: Restart Fusion 360

Close Fusion 360 completely

Reopen Fusion 360

Open the SendCutSend add-in

The red “Connect with SendCutSend” button should now be gone.

Important notes

DevTools must be open before authorization

Paste the redirect URL, not the initial authorize URL

Do not close Fusion between authorization and pasting the redirect

PKCE requires the same Fusion session to stay open

Why this workaround exists

The SendCutSend Fusion add-in depends on a fusion360:// callback to complete OAuth.

When:

the Fusion launcher fails,

OS protocol handlers break, or

browser security blocks the callback,

Fusion never receives the authorization result.

This script manually finishes the step that isn't working.
