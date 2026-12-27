# Vibed OS calm shell prompt & handy aliases
export PATH="$HOME/.local/bin:$PATH"
PS1='\[\e[38;5;75m\]\u\[\e[0m\]@\[\e[38;5;141m\]vibed\[\e[0m\] \[\e[38;5;245m\]\w\[\e[0m\] \$ '
alias ll='ls -alF --color=auto'
alias preview='vibed-preview'
alias settings='vibed-settings'
