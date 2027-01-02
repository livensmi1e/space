---
title: "Software engineer lecture given by Mr. Rob Pike"
date: "2026-02-21"
time: "10:18 PM"
description: ""
tags: ["swe"]
isDraft: true
---

## Context

A sleepless night and some YouTube scrolling led to [COMP1531 Week 4 Lecture 2 | Rob Pike and HTTP](https://www.youtube.com/watch?v=SlasmhEcXDo&t=4523s). The title sounded like a talk about HTTP. The part that stuck was a question about how to know whether a program is correct.

## Lot of things to learn

He defineds what software engineering is, who is software engineer. He also presented some important characteristics of software engineering (in order in the lecture):

### Correctness

Adding three numbers looks trivial at first. Pike showed a tiny program and asked, "How do you know it is correct?"

```python
def sum(a, b, c):
    return a + b + c
```

In the example, `sum(0.5, 0.2, 0.1) = 0.7(9)`. Floating-point arithmetic explains the gap from `0.8`. The larger question is what the program was supposed to return in the first place. If a three-line program can leave that unclear, what about a program with thousands of lines?

### Specification

The problem he gave, write a program that add 3 numbers is missing details. What kind of number? Is it interger? Floating point?... So correctness must be based on specification.

Even integers can overflow. A specification gives a basis for judging correctness. The next question is how the software behaves when something goes wrong.

### Reliability
