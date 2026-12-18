-- Enkl.app: runs the Enkl app server and carries out its actions.
-- The server writes one AppleScript into a private folder (only this user can
-- write there); Enkl runs it itself, so macOS asks "Enkl" (not node or
-- osascript) for Accessibility and Automation. New actions need no rebuild.
-- __DIR__ and __NODE__ are filled in by make-mac-app.sh.

property pid : ""
property q : ""

on run
	set q to (POSIX path of (path to home folder)) & "Library/Application Support/Enkl"
	do shell script "mkdir -p " & quoted form of q & " && chmod 700 " & quoted form of q
	set pid to do shell script "cd '__DIR__'; ENKL_QUEUE=" & quoted form of q & " '__NODE__' serve.mjs < /dev/null > /tmp/enkl-app.log 2>&1 & echo $!"
end run

-- Opening Enkl.app again while it runs: bring the Enkl window back.
on reopen
	do shell script "open " & quoted form of "__DIR__/../desktop/Enkl Call.app"
end reopen

on idle
	-- The Enkl window was closed: end Enkl completely.
	if (do shell script "f=" & quoted form of (q & "/quit") & "; if [ -f \"$f\" ]; then rm -f \"$f\"; echo yes; fi") is "yes" then
		tell me to quit
		return 1
	end if
	set f to q & "/cmd.applescript"
	set src to ""
	try
		set src to do shell script "f=" & quoted form of f & "; if [ -f \"$f\" ]; then cat \"$f\"; rm -f \"$f\"; fi"
	end try
	if src is "" then return 0.2
	set res to "ok"
	try
		set r to run script src
		try
			if r is not missing value then set res to r as text
		end try
	on error e
		set res to "error: " & e
	end try
	do shell script "printf %s " & quoted form of res & " > " & quoted form of (q & "/result")
	return 0.2
end idle

on quit
	if pid is not "" then do shell script "kill " & pid & " || true"
	continue quit
end quit
