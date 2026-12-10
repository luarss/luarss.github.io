+++
date = '{{ .Date }}'
draft = true
# true = an LLM wrote or substantially drafted this; log every prompt in prompts/<slug>.md
ai_assisted = false
title = '{{ replace .File.ContentBaseName "-" " " | title }}'
+++
