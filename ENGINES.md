# Engine options

Status: findings from 2026-12-26. No engine is chosen here. Claude suggests one to the owner of the game
after the interview, based on his answers, and he decides.

## How Claude uses this file

1. Finish the interview first. The engine follows from the game, not the other way round.
2. Take the two engines that fit his answers best. Show both, with what he gains and what he gives up. The game is meant
   to be a downloaded PC game: the browser is for quick tests of an idea, and an engine choice only if he asks for it.
3. Suggest one of them, say why in his case, and say which answer would change the suggestion.
4. If he already wants a certain engine, take that seriously: say what it needs from him, then help with it.
   Speak up only when it breaks something he said he wants, or when the PC cannot run it.
5. If the two are close, build the same tiny grey-box test in both and compare. He judges how it feels,
   Claude reports how many tasks and how much of the limit each one took.
6. After he has chosen, check price, licence and version of that one engine once. They change.
7. Write the choice, the reasons and the runner-up into `docs/SPEC.md`. After real content exists, changing the
   engine is practically a restart.

## The PCs

- **His PC:** in `CLAUDE.md`, looked up during the setup. Look it up again (command in `CLAUDE-SETUP.md`, step 1)
  only if it is missing or he has a new PC. Never ask him for it.
- **Still to ask:** the PCs of his friends.

### Fit to his PC

Starting points, so adapt them to what is really there:

| His PC has | Engine | Work |
|---|---|---|
| Less than 16 GB memory, or no separate graphics card | Godot first, Unity only for something small, not Unreal | Small textures, one test player at a time, close the engine before a big job |
| 16 GB or more and a mid-range graphics card | Godot or Unity. Unreal asks for more | Normal sizes. Server and two test players together, if it stays smooth |
| 32 GB or more and a graphics card with 8 GB or more | All of them, the PC rules nothing out | Larger textures while building, server and several test players at once, longer Blender jobs |
| Little free disk space | Godot (about 2 GB). Unity and Unreal need much more | Clear old builds in `build/`, say early when it gets tight |

- A strong PC hides slow games. Every milestone is tested on the weakest PC in the group.
- The PC does not change how much Claude can do alone in each engine. That stays the bigger difference.

## At a glance

| | Godot 4 | Unity 6.7 | Unreal 5.9 | Browser (quick tests) | Roblox Studio |
|---|---|---|---|---|---|
| What friends do to play | Download | Download | Download | Open a link | Open Roblox |
| How much Claude can do alone | Most: files are text, runs from the command line | Much, but scenes often need the editor | Least: levels and visual scripts are not text | Most: Claude can also see and click the game | Scripts and test play; map and models stay in Studio |
| Separate server | Included, normal download | Included as a build type | Needs the engine built from source, plus C++ | Small hosted server | Supplied by Roblox |
| Networking for shooters | Basics only. Own movement prediction and hit rewind come from an add-on or are built | Ready-made in add-ons, some free, some paid | Movement prediction included. No ready hit rewind found | Mostly built by hand | Not researched |
| Realistic graphics | Weaker | Good | Strongest | Limited | Limited, own style |
| PC for the person building | Light: 8 GB memory recommended | 8 GB minimum, more is wise | 32 GB memory and an 8 GB graphics card recommended | Light | Not checked |
| Cost | Free | Free under 200,000 USD a year | Free at this size | Free to start | Free to start, rules for publishing |

"Hit rewind" means the server looks back to what the shooter saw. "Prediction" means your own moves show at once
and the server confirms them.

## The options one by one

### Godot 4
- **Good:** free under the MIT licence, with no rule about AI tools on its licence page. Scenes and code are text, so
  Claude can edit them and Git can combine changes. About 2 GB on disk with all parts. In the few reports found, it is the
  engine people pick most often when Claude writes the game (December 2026), up to a role-playing game of 60,000 lines.
- **Weak:** the least proven for shooters. The engine has no prediction or hit rewind. The free add-on netfox offers
  prediction, but its guide does not describe rewinding targets for instant-hit guns. Weaker at realistic graphics,
  very large worlds and ready-made shooter tools. Some report scene files that broke after Claude edited them, so start the
  scene after each such edit.
- **Worth doing early:** a hit test, if players shoot at each other.
- **Version:** 4.8 came out on 10 December 2026, so Claude does not know it well yet. 4.7.2 is the older, better known one.

### Unity 6.7
- **Good:** the widest choice of ready networking for shooters, a normal server build, many tutorials and assets.
- **Networking choices**

| Add-on | Hit rewind | Cost and conditions |
|---|---|---|
| Photon Fusion 2 | Included, only in Server or Host mode | Free up to 100 players online at once. Needs Photon's cloud, also with an own server |
| FishNet Pro | Included in the paid version | From 10 USD once |
| Mirror | Marked as beta, prediction unfinished | Free. Used by known games |
| PurrNet | Included | Free. Little track record |
| Netcode for Entities | Included | Free. A different and harder way to build the whole game |
| Netcode for GameObjects | Not included | Free. Not a good base for a shooter |

- **Weak:** since 16 November 2026 its terms let AI tools use Unity only through approved routes. Unity's own
  command-line tool is one, and Unity can withdraw it. Whether the free tier covers tests run by an AI is unclear.
  Reports from people using Claude say more has to be done by hand in the editor.
- **Needs from him:** some editor work. Tell him once that the terms are unclear about AI-run builds on the free tier, and
  offer to write the question to Unity. He can start meanwhile. No third-party tools that let an AI control the editor.

### Unreal 5.9
- **Good:** the strongest graphics and large worlds. Movement prediction is included. Many shooters use it.
- **Weak:** the server needs the engine built from source and a C++ project. Levels and visual scripts are files
  that Claude cannot edit as text and that two people cannot combine. No ready hit rewind was found in the pages read.
- **Needs from him:** a strong PC, a lot of disk space, and much work by hand in the editor. It becomes a
  better option if someone who knows Unreal joins.
- **Cost:** free for him. Epic takes 5 percent only of what a game earns above 1 million USD. Its engine licence (read
  2026-12-26, opens only in a normal browser) names no rule about AI tools. Content from Epic's shop has its own terms.

### Browser (quick tests of an idea, not the final game)
- **Good:** one plain web page needs nothing installed, and Claude can open, play and see it itself.
- **Weak:** not a downloaded PC game. Limited graphics. Fast shooters are harder. It shows whether an idea is fun, not how
  hits, network or looks will be in the real engine. The code is thrown away.
- **Fits when:** he wants to try an idea before the interview, before the engine is chosen, or before it is built properly.
- **Only if he asks for a real browser game:** TypeScript with Phaser for 2D or Babylon.js for 3D. Friends join by link.

### Roblox Studio
- **Good:** servers, accounts and chat are supplied. It has an official connection for Claude.
- **Weak:** everyone needs Roblox, and its rules, age checks and fees apply. Only the scripts can live in GitHub.
- **Fits when:** the friends already play Roblox and the least technical work matters most.

### s&box
- Sharing a standalone game needs approval first, and that part is still a preview. Risky as a base today.

## Which answers point where

These are starting points, not decisions. Two or more often fit.

| What he says | Look first at | Also consider | Why |
|---|---|---|---|
| Shooting between players matters most, small groups | Unity with Fusion or FishNet Pro; Godot | Unreal with an experienced person | Unity has the ready hit rewind. Godot is easier for Claude but must prove it |
| Together against the computer | Godot | Unity | Hits do not have to be as strict |
| Turn-based or slow | Godot | Any | The hard network work disappears |
| Realistic graphics are a must | Unreal, Unity | | If the PC and the manual work are fine for him |
| Claude should do nearly everything | Godot | Unity | Text files, tests from the command line |
| He enjoys working in an editor himself | Unity, Unreal | Godot | Then manual work is not a drawback |
| Weak PC, 8 GB memory | Godot | | Unreal is out |
| Cars or physics matter | Unity, Unreal | Godot after a test | Networked vehicles are hard everywhere, so test first |
| 50 or more players in one place | Unity, Unreal | | No option is a safe promise. Measure first |
| Lowest running cost | Godot | Unity | The server costs about the same for all downloads |
| He wants to sell it one day | Any | | Check the licence and the Claude plan first |

## What stays the same with every engine

The separate server, the rules for items and the database, the GitHub setup, the interview, the grey-box build
order and the way of working do not depend on the engine. The part that saves items is its own small
program, so it survives an engine change.

## Not confirmed

- No report was found of anyone building a networked shooter with Claude in any of these engines.
- How much of the Pro limit each engine uses is not known.
- Unity's pages disagree about what the free tier allows for AI tools.
- Whether FishNet, Mirror and PurrNet support Unity 6.7 was not checked, nor netfox with Godot 4.8.

## Sources

- Godot: [server export](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_dedicated_servers.html),
  [multiplayer](https://docs.godotengine.org/en/stable/tutorials/networking/high_level_multiplayer.html),
  [licence](https://godotengine.org/license/), [netfox](https://github.com/foxssake/netfox)
- Unity: [terms](https://unity.com/legal/terms-of-service),
  [editor terms](https://unity.com/legal/editor-terms-of-service/software),
  [prices](https://unity.com/products/pricing-updates),
  [Fusion hit rewind](https://doc.photonengine.com/fusion/current/manual/advanced/lag-compensation),
  [Fusion prices](https://ai.photonengine.com/pricing.md),
  [FishNet Pro](https://fish-networking.gitbook.io/docs/overview/readme/pro-projects-and-support.md),
  [Mirror](https://github.com/MirrorNetworking/Mirror), [PurrNet](https://github.com/PurrNet/PurrNet)
- Unreal: [server](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-dedicated-servers-in-unreal-engine),
  [hardware](https://dev.epicgames.com/documentation/unreal-engine/hardware-and-software-specifications-for-unreal-engine),
  [licence](https://www.unrealengine.com/eula/unreal)
- Others: [Roblox connection](https://create.roblox.com/docs/studio/mcp),
  [s&box export](https://sbox.game/dev/doc/exporting/)
