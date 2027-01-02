---
title: "My first time got Ransom Attack"
date: "2025-03-16"
time: "10:36 PM"
description: "A PostgreSQL database went missing twice. The second time, a ransom note was waiting."
tags: ["experience", "security"]
---

## Story

A project deployed with Docker Compose ran three services, including a PostgreSQL container.

The API worked in Swagger, and the docs went to the team. A day later, all the data had disappeared. With no idea what had happened, I connected over SSH and redeployed. Everything worked again until the data disappeared a second time.

This time, GPT suggested a few PostgreSQL commands for checking the databases and relations. Running `\l` to list the databases turned up something unexpected.

![listing database result](../../assets/images/writings/listing-db.png)

What the heck? The unfamiliar database was `readme_to_recover`. Connecting with `\c readme_to_recover` and running `\dt` showed a relation.

![readme relation](../../assets/images/writings/dt.png)

The relation contained a ransom note.

![got hacked](../../assets/images/writings/hacked.png)

The demand was 0.0053 BTC, about 11.5 million Vietnamese đồng at the time. It felt like getting treated as a billionaire. :)

## Response {#how-i-mitigate}

I changed the PostgreSQL container's default username and password, removed the port mapping from Docker Compose, and replaced the DigitalOcean instance.

## Takeaways {#what-i-learn}

Two things to remember on the next deployment.

- Use secure password, always
- Check port carefully when binding port in docker compose, as it will override the rule in ufw.
