# Technical rules and tests

For Claude. Read this before work on networking, hit registration, saving, login or the server.
Only the rows whose "when" fits the game apply. Test values are proposals to start from, not industry standards.

Fixed are only the rows about who decides the results, the database, logins and licences. The others are advice: name the
risk once, then build what he wants. A test that has not passed yet never stops him from going on.

## Rules

| Rule | When | Why |
|---|---|---|
| Build every networked feature for a separate server from the first playable version. The same server program can run on his own PC or on a rented one. | Any multiplayer game | Adding multiplayer later means rewriting large parts. |
| Clients send wishes only, such as move, aim, use, fire. The server decides the result and checks every message for size, rate and sense. | Any multiplayer game. For friends only, basic checks are enough. For strangers, check everything strictly. | A changed game client can lie. Moving authority to the server later means a rewrite. This does not stop aim cheats. |
| Run the simulation at a fixed step that does not depend on picture rate. Keep step rate and send rate as settings. Start at 60 steps and 30 to 60 updates per second, then measure. | Any real-time game. Not needed for turn-based games. | Movement and weapons tied to picture rate must be rewritten. The number itself is cheap to change. |
| Number every input. Use one shared movement module on client and server. The client predicts, the server corrects, the client replays. Sprint, lean and similar moves go through the same module. Draw between two steps, so that fast screens stay smooth, and draw others about 100 ms late, between two snapshots. | Real-time games where a player controls a character directly | Without it, controls feel late. Moves added outside this path cause jerky corrections. |
| The server keeps a short history of targets and hit shapes. For each shot it goes back to what the shooter saw, tests the hit, and refuses anything beyond a limit. Start with a history of 500 ms and a limit of about 200 to 250 ms. | Only when players shoot at each other | This is what makes hits match the screen. The limit stops very late hits. The values are starting proposals. |
| Hit shapes and body poses are computed on the server from shared state, not from the drawn animation. Keep free physics bodies out of the hit path. | Only when shots can hit body parts or moving poses | A server without graphics may not move the skeleton. Then hits do not match what players see. |
| Decide per weapon type between instant hit and travelling bullet. Both go through one server-side shot system with a shot log. | Only when there is shooting | They need different server code. A shot log turns a complaint about missed hits into something Claude can check. |
| The game client never contacts the database and never contains a password or key. | Any game that saves anything on a server | Everything in a downloaded game can be read by its players. |
| Light saving: the server alone writes through one save module, with a version number in the data. One small local database file is enough. Loot: only the server creates it, one row per item with one owner, moved completely or not at all, and a repeated request does nothing new. | One server for invited friends, no trading | Keeps the start light. One save module makes a later move to a full database possible. |
| Full saving: a small separate backend is the only program that writes to PostgreSQL. Each item is one row with a unique number and exactly one place. Each move is one transaction (all or nothing) that locks the rows in a fixed order. | Only for items with value and trading, strangers or several servers | Doubled items come from half-finished or simultaneous moves. It is a recommended design, not a guarantee. |
| Every change request carries a unique number, so a repeat does nothing new. New items are created in one place only, with a reason. A history that the game account cannot edit records every change. | Only with full saving | Covers repeated rewards, retries and bugs that locking alone does not catch. The history lets him remove doubled items without resetting everyone. |
| A character belongs to one server instance at a time. Each login gets a higher session number, and writes with an older number are refused. Write down what happens on disconnect and on server crash. | Only when saved items or characters can move between instances | A frozen old server that saves late is a classic way to double items. |
| Database queries always pass player text as parameters. The backend uses its own limited database account. The database listens only on its own machine. | Whenever a database exists | Stops injection attacks and limits damage from a mistake. |
| No own passwords. Use invite keys and an allowlist among friends, and a platform login such as Steam or Discord later. Keep an internal player number and link logins to it. | From the first version that must know who someone is | Stolen password lists are a known disaster in online games. The internal number lets the login method change without losing progress. |
| One server program takes map, port and instance number as settings. No hosting company's code inside the game logic. | Any game with a dedicated server | More instances become more copies of the same program. Game hosting companies do close down. |
| Server and client compare version numbers at joining. A mismatch gives a plain message to update. | Any downloaded multiplayer game | Friends on old versions cause errors that look like network bugs. |
| The game never shows a server address, invite key, login or real name on the screen, also not in menus, errors or debug text. What is typed there is hidden, and servers have names. | Any multiplayer game | Players stream games. A visible address invites attacks, a visible key lets strangers in. |
| Data has version numbers and upgrade steps. Daily backup goes off the server, and a restore is tried before items matter. | Saved progress of any value. For light saving a simple copy is enough. | Without it, one update or disk failure means a wipe. |
| Decide what the world does when nobody is online. Default: time stops. | Only for a world that stays up | Otherwise events that run unattended can take over the whole map. |
| The server sends each player only what that player needs, through one filter point. The filter may start by letting everything through. | Players against each other, or large maps | Cheats can read any position that was sent. Adding the filter point later touches all network code. |
| Placed objects have an owner, a position and a type in the same save system as items. | Only when players build or store things in the world | Building saved as a special case becomes a second, weaker save system. |
| Pin exact versions of engine and add-ons. For a new add-on, say what it is, who makes it and which licence it has. Claude reads the installed version's documentation before network code. | Always | Model memory of library details is often outdated, and add-ons are code that runs on everyone's PC. |
| Keep all displayed text in one table, inputs as named actions, and settings in data files. | Always | Costs almost nothing now. Makes languages, controllers and balancing cheap later. Friends can help by editing data files. |
| Only own or licensed assets, listed with source and licence. Never use leaked or unlicensed game code, such as copied server code of other games. Use an original name. | Always | Ideas and rules may be reused. Names, art and code may not. One bad source can spoil the whole project. |

## Tests

These are milestones, not a routine. Each runs once when its "when" is reached, and again only after a change to that
part. At a normal save only the quick check command runs. Do not build test systems beyond this list.

| Test | When | Passed when |
|---|---|---|
| Two PCs on two different home connections join one server, play a full round, and one player drops and rejoins. | Every game, first milestone | Three rounds in a row without a restart of the server and without help from a developer. The rejoined player is seen correctly by the others. |
| One check command builds the game, starts a headless server, connects two bots, lets one leave and come back, and prints the result. | Every game, before content is added | It prints pass, confirms that the build files exist, and prints fail when a fault is put in on purpose. |
| Release test: a friend with no tools installs the build, starts it, and gets a second version. | Every downloaded game, before serious building | The friend plays both versions, an old version is refused with a clear message, and every Windows warning is written down. Nobody turns antivirus off. |
| Movement under bad network: 0 ms, 60 ms, 100 ms with 1 percent loss, 200 ms with 3 percent loss and uneven delay. | Real-time games | Own movement reacts at once in all four. No visible jerks at 60 ms. He accepts the feel at 100 ms. The game stays usable at 200 ms. |
| Hit test: bots strafe, crouch and peek while shots are fired under the same four networks. Every shot is logged with what the client saw and what the server decided. | Only when players shoot at each other. Once shooting is fun in grey, before finished maps, weapons or art. | Proposed values, not an industry standard: client and server agree on at least 99 percent of shots up to 60 ms and 97 percent at 100 ms with 1 percent loss. Rewound targets are within 10 cm in 99 percent of shots. No hit is accepted beyond the limit. He approves the feel himself. |
| Bullet travel test: the same as the hit test with slow and fast bullets, moving targets and thin walls. | Only with travelling bullets | No bullet passes through a wall or target. The agreement limits of the hit test are met. |
| Load test with bots at the wanted player count plus 25 percent, and the wanted number of computer enemies, on the server type he plans to pay for. | Only for more than about 10 players, once the small version is fun | 99 percent of server steps take under half the time available. At 60 steps per second that is about 8 ms. Memory does not keep growing during a long run. |
| Several instances at once: start two or more copies on one machine, move a player between them, stop one by force. | Only when more than one instance is planned | The other instances continue. The player is never in two places. No saved data is lost beyond the written crash rule. |
| Item attack test: same request sent twice, many pickups of one item at once, two trades of one item, backend killed in the middle, late save from an old server, negative and huge amounts, and database code typed into names. | With full saving. With light saving only when loot is kept, and only three: the same request twice, many pickups at once, database code in names. Always on a test database. | Items present equal items created minus items destroyed, every time. No item is in two places. No attack text is executed. |
| Backup and restore into an empty test database. | Any saved progress with value | Player and item counts match, and the game starts on the restored data. |
| Vehicle or physics test: one driver, one passenger, one watcher, with 100 ms delay. | Only with networked vehicles or physics objects | Driver control reacts at once, the passenger stays in place, and the watcher sees no jumps in normal driving. |
| Empty world test: leave the server running with nobody online, then return. | Only for a world that stays up | The world is in the state the written rule promises. |
| Look test: one small room in the wanted style, with the wanted number of characters, on the weakest PC in the group. | When the look is a must-have for him | He accepts the look, and that PC keeps the picture rate the group has agreed on. |

## Decisions that are expensive to change

| Decision | Options | Cost of changing later | Kind |
|---|---|---|---|
| Real-time or turn-based, and shooting or no shooting | Turn-based; real-time without shooting; shooting against computer enemies; shooting between players | Very high from the light side to shooting between players. Movement and network code are rewritten. Low in the other direction. | his choice |
| Camera | First person; third person; both; from above; 2D | High. Animations, hit fairness, map scale and what the server must hide all change. Supporting both costs more than either one. | his choice |
| Most players in one place | 2 to 8; about 10 to 30; 50 or more | High upwards. It can force a new server design, a smaller world or another engine. Low downwards. | his choice |
| Session form | Separate matches or runs; a world that stays up; both | High from matches to a lasting world, because world saving, wipes and logout rules are new. Medium the other way. A server with a configurable lifetime helps. | his choice |
| What stays between sessions and whether it can be lost or traded | Nothing; simple progress; valuable items; valuable items with trading | Low to medium from nothing to simple progress. High to valuable items after content exists. Trading adds the most ways to double items. | his choice |
| Vehicles, physics objects, building or destruction | None; some; central to the game | High. Each touches network code, server load and saving. | his choice |
| Instant hits, travelling bullets or both | Instant; travelling with drop; both | Medium if one shot system was planned. High if weapons were written one by one. | his choice |
| Art style | Any style he likes, from plain to realistic | High once many assets exist. Nearly free while the game uses plain shapes. | his choice |
| Engine and language | See ENGINES.md. Suggested after the interview, decided by him | Practically a restart of the game. A separate item backend and the written design survive. Cheap only while there is little to redo. | technical |
| Who decides results | Separate server; one player's game acts as host; players trust each other's games | Very high. Default is the separate server, also when it runs on his own PC. | technical |
| Who may run a server that writes valuable items | One trusted machine; friends; anyone | High from one to anyone. Outside servers would need their own separate progress. | technical |
| Database form | No saving; small local file; PostgreSQL behind a backend | Medium with one save module. High and risky after players own valuable items. | technical |
| Player identity | Invite key with internal player number; platform login; own passwords | Low if an internal number exists from the start. High if a login name is used as the identity. Own passwords are ruled out. | technical |
| Hobby or money | Never earns money; may earn money | Possibly a clean restart of the code. Claude's consumer terms can forbid commercial use on Pro, depending on the country, and reuse of Pro-made code in a sold game is an open question. | practical |
| Source and licence of art, sound and code | Own work; free with recorded licence; bought packs; unclear sources | High. Unclear items must be found and replaced one by one. Bought packs may also limit sharing in the repository. | practical |
| Friends only or open to strangers | Friends by invite; later public | Medium for the code if the server decides everything. High in ongoing work: cheating, reports, privacy duties, support and hosting. | practical |

The engines are compared in [ENGINES.md](ENGINES.md). Once an engine is chosen and real content exists, change it
only for a measured reason: a named test still fails after two redesigns, the server cannot hold the chosen
player count, or a must-have look cannot be reached in a small test. Repeat the same test in the runner-up first.
