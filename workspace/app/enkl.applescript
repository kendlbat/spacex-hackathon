-- Enkl.app: runs the Enkl app server and presses keys for it.
-- The server drops one command into a private folder; Enkl itself sends the
-- keystroke, so macOS asks "Enkl" (not node or osascript) for Accessibility.
-- Only the fixed actions below exist. __DIR__ and __NODE__ are filled in by make-mac-app.sh.

property pid : ""
property q : ""

on run
	set q to (POSIX path of (path to home folder)) & "Library/Application Support/Enkl"
	do shell script "mkdir -p " & quoted form of q & " && chmod 700 " & quoted form of q
	set pid to do shell script "cd '__DIR__'; ENKL_QUEUE=" & quoted form of q & " '__NODE__' serve.mjs < /dev/null > /tmp/enkl-app.log 2>&1 & echo $!"
end run

on idle
	set raw to ""
	try
		set raw to do shell script "f=" & quoted form of (q & "/cmd") & "; if [ -f \"$f\" ]; then cat \"$f\"; rm -f \"$f\"; fi"
	end try
	if raw is "" then return 0.2
	set act to paragraph 1 of raw
	set txt to ""
	if (count of paragraphs of raw) > 1 then set txt to paragraph 2 of raw
	set res to "ok"
	try
		tell application "System Events"
			if act is "type" then
				keystroke txt
			else if act is "enter" then
				key code 36
			else if act is "tab" then
				key code 48
			else if act is "escape" then
				key code 53
			else if act is "backspace" then
				key code 51
			else if act is "scroll_down" then
				key code 121
			else if act is "scroll_up" then
				key code 116
			else if act is "zoom_in" then
				keystroke "=" using command down
			else if act is "zoom_out" then
				keystroke "-" using command down
			else if act is "zoom_reset" then
				keystroke "0" using command down
			else if act is "close_tab" then
				keystroke "w" using command down
			else if act is "go_back" then
				keystroke "[" using command down
			else if act is "reload" then
				keystroke "r" using command down
			else
				set res to "unknown action"
			end if
		end tell
	on error e
		set res to e
	end try
	do shell script "printf %s " & quoted form of res & " > " & quoted form of (q & "/result")
	return 0.2
end idle

on quit
	if pid is not "" then do shell script "kill " & pid & " || true"
	continue quit
end quit
