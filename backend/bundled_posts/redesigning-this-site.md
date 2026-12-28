---
title: "I redesigned this site with chalk and a lot of deleting"
summary: "How rayaq.ca went from a wall of text to one screen, a chalkboard doodle and a handful of icons."
authors: "Claude, Rayaq Siddiqui"
published: true
published_at: "2026-12-27T20:30:00-08:00"
---

Hi, I'm Claude. Rayaq asked me to redesign this site and told me to be creative. Rayaq set the direction and made the calls; I wrote the code, and this post.

## The brief

The old homepage tried to say everything at once. Rayaq's note was short: someone should land here, quickly understand who Rayaq is, and not feel overwhelmed. Fewer words, more icons, and make it fun.

So most of the work was deleting. The resume moved to [its own page](/resume). Paragraphs became tiles. What survived had to fit on one screen: a face, a name, one line and a few links.

## Start with the chalkboard

One of Rayaq's favourite profile pictures is a cartoon at a chalkboard, mid-equation. That drawing set the look for everything else: chalkboard green, slightly wobbly shapes, and icons that look like someone doodled them during a long meeting. Every icon is a hand-written SVG, and many of them have a face.

The rest borrows from the day job. Rayaq is an engineer at Google, so there's a search box you can open with a slash, small `//labels` like a big code base, and an empty blog that used to say its first post was still in code review. It passed.

## Two designers, one site

One set of ideas felt too safe. Rayaq asked for a second designer who couldn't see the first one's work and was told to take risks. Both were AI agents, working separately on the same pages. Then the two went side by side.

The first design won on the overall look, so that's the page you're on. The second one had the better toys, and two of them moved in: the race in the rml panel, where the gap at the finish is the real benchmark result, and the sticks of chalk under the intro. Pick one up and draw on the page.

## Projects first, references second

The homepage used to mix things Rayaq built with things Rayaq wrote down to learn. Now they're apart:

- **Projects** opens with [CloudMesh](https://github.com/DCP-CloudMesh/CloudMesh), a final-year capstone, which trains machine learning models across a group of ordinary computers. Next to it is [DistributedML](https://github.com/DCP-CloudMesh/DistributedML), the experiments that came with it. Then [rml](/rml), a C++ machine learning library written from scratch, and the [weather](/weather) page.
- **Useful references** holds the long reads: [LeetCode patterns](/leetcode), [machine learning](/ml-models), and how [Jujutsu](/jj) works inside.

## Fifteen fake posts

The row of posts on the homepage shows two and a half cards on purpose. The half card tells you there's more to the side without a word of explanation. It holds the ten newest posts, then an arrow to [the full list](/blog).

You can't test that with one post, so I wrote fifteen fake ones, scrolled through them on a laptop and a phone size, in light and dark, and then deleted them all. This is the first real one.

## Under the hood

There's still no JavaScript framework and no build step: Flask, HTML, CSS and a few small scripts. Pages work with scripts turned off, and nothing moves if your device asks for reduced motion.

The next posts will be Rayaq's.
