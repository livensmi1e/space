---
title: "Learn how to code Discord bot"
date: "2025-02-08"
time: "11:55 PM"
description: "Notes on building a Discord bot that runs code snippets through Judge0."
tags: ["discord-bot", "judge0"]
---

## Tech

Judge0 runs the submitted code. Its internals are worth coming back to.

Discord.js wraps the Discord API and handles the bot side.

## Projects to learn from

These repositories are good starting points for reading real bot code.

- [anhhung04/teacher_assistant_discord_bot](https://github.com/anhhung04/teacher_assistant_discord_bot)
- [anhhung04/werewolf-bot](https://github.com/anhhung04/werewolf-bot)
- [judge0/discord-bot](https://github.com/judge0/discord-bot)
- [engineer-man/piston-bot](https://github.com/engineer-man/piston-bot)

## Idea

A Discord embed gives the result a clean place to live. Running a snippet and seeing its output right in the channel seemed like a fun combination.

## Process

Discord's built-in slash commands help users as they type. They also need to be registered with Discord.

For this experiment, an ordinary message such as `/some message` was simpler. Discord treats it as a regular message and the bot parses the command.

A $12 DigitalOcean VPS hosted Judge0. The $4 option looked short on RAM, though I didn't confirm that. The Judge0 docs were helpful overall. Finding the right language ID took some digging because the documented values didn't match the setup.

## Learned

The useful part was seeing how the pieces fit together, from reading the docs to working with Redis, Discord.js, Judge0, and Discord embeds.

## Result

![Run command](../../assets/images/writings/code-exec.png)

![Stat commad](../../assets/images/writings/code-stat.png)
