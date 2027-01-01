import csv,sys
H=["ID","Asset","Scope","Size","Frames","Priority","Status","In code today"]
P0,P1,P2="P0 Current game","P1 Combat update","P2 Expansion"
NS="Not started"
rows=[]
def add(cat,lines):
    for l in lines.strip().split("\n"):
        a=l.split("|")
        a=[x.strip() for x in a]
        id_,asset,scope,size,fr,pr,code=a
        rows.append([cat,id_,asset,scope,size,fr,{"0":P0,"1":P1,"2":P2}[pr],NS,code])
B="Not built";S="SVG placeholder";C="CSS placeholder"
add("Environment",f"""
ENV_001|Floor, temple marble|Coruscant|32x32|6 variants|0|{C}
ENV_002|Floor, gold mosaic inlay|Coruscant|32x32|9 pieces|0|{C}
ENV_003|Floor, durasteel deck plate|Coruscant|32x32|4 variants|0|{C}
ENV_004|Floor, data conduit strips|Coruscant|32x32|4 shapes x 4 frames|1|{B}
ENV_005|Floor, edge shadow pieces|Coruscant|32x32|8 pieces|0|{B}
ENV_006|Stairs and ramps|Coruscant|32x32|4 pieces|1|{B}
ENV_007|Wall, temple stone autotile|Coruscant|32x32|47 tile set|0|{C}
ENV_008|Wall, carved relief panels|Coruscant|32x32|4 variants|0|{B}
ENV_009|Wall, archive shelf recess|Coruscant|32x48|2 variants x 4 frames|0|{S}
ENV_010|Wall, skyline viewport|Coruscant|32x48|3 variants x 6 frames|1|{B}
ENV_011|Wall, carved medallion|Coruscant|32x32|3 variants|0|{S}
ENV_012|Wall, Republic service bulkhead|Coruscant|32x32|47 tile set|1|{B}
ENV_013|Temple column|Coruscant|32x96|2 variants|0|{S}
ENV_014|Doorway, temple arch|Coruscant|64x64|1 piece|0|{B}
ENV_015|Door, sliding blast door|Coruscant|32x48|2 states x 6 frames|1|{B}
ENV_016|Landing pad|Coruscant|64x64|8 frames|0|{S}
ENV_017|Meditation brazier|Coruscant|32x48|6 frames|0|{S}
ENV_018|Temple garden planter|Coruscant|32x32|3 variants x 4 frames|0|{S}
ENV_019|Archive terminal|Coruscant|32x32|2 states x 4 frames|0|{B}
ENV_020|Holo projector table|Coruscant|32x32|8 frames|1|{B}
ENV_021|Bench and meditation seat|Coruscant|32x32|3 variants|1|{B}
ENV_022|Fountain|Coruscant|64x64|8 frames|1|{B}
ENV_023|Hanging banner|Coruscant|32x64|2 variants x 6 frames|1|{B}
ENV_024|Cargo crate stack|Coruscant|32x32|4 variants|0|{B}
ENV_025|Wall sconce lamp|Coruscant|32x32|4 frames|1|{B}
ENV_026|Light shaft overlay|Coruscant|64x128|2 variants|1|{B}
ENV_027|Floor inlay insignia|Coruscant|32x32|3 variants|0|{S}
ENV_028|Backdrop, far skyline|Coruscant|1024x256|tileable|0|{S}
ENV_029|Backdrop, mid skyline|Coruscant|1024x256|tileable|0|{S}
ENV_030|Backdrop, Jedi Temple silhouette|Coruscant|512x256|1 sprite|0|{S}
ENV_031|Backdrop, sky and time of day|Coruscant|1024x256|3 variants|1|{C}
ENV_032|Backdrop, twinkling stars|Coruscant|512x128|6 frames|1|{S}
ENV_033|Floor, scorched grating|Ferrowake|32x32|4 variants|0|{C}
ENV_034|Floor, cracked slag ground|Ferrowake|32x32|6 variants|0|{C}
ENV_035|Floor, molten channel|Ferrowake|32x32|4 shapes x 6 frames|0|{C}
ENV_036|Floor, cooled obsidian crust|Ferrowake|32x32|3 variants|1|{B}
ENV_037|Floor, hazard stripe plating|Ferrowake|32x32|6 pieces|1|{B}
ENV_038|Floor, edge shadow pieces|Ferrowake|32x32|8 pieces|0|{B}
ENV_039|Wall, riveted furnace plate autotile|Ferrowake|32x32|47 tile set|0|{C}
ENV_040|Wall, refractory brick|Ferrowake|32x32|16 tile set|1|{B}
ENV_041|Wall, pipe bank|Ferrowake|32x32|3 variants x 4 frames|0|{S}
ENV_042|Wall, glowing fissure|Ferrowake|32x32|2 variants x 6 frames|1|{B}
ENV_043|Door, blast shutter|Ferrowake|32x48|6 frames|1|{B}
ENV_044|Cargo lift platform|Ferrowake|64x64|8 frames|1|{B}
ENV_045|Landing pad|Ferrowake|64x64|8 frames|0|{S}
ENV_046|Pipe junction and run|Ferrowake|32x32|6 pieces|0|{S}
ENV_047|Girder and truss|Ferrowake|32x32|4 pieces|0|{S}
ENV_048|Slag pool|Ferrowake|32x32|6 frames|0|{S}
ENV_049|Smelter furnace|Ferrowake|64x64|8 frames|1|{B}
ENV_050|Crane arm|Ferrowake|64x96|8 frames|1|{B}
ENV_051|Press machine|Ferrowake|64x64|8 frames|1|{B}
ENV_052|Conveyor belt|Ferrowake|32x32|4 dirs x 4 frames|1|{B}
ENV_053|Ore cart and rails|Ferrowake|32x32|6 pieces|1|{B}
ENV_054|Coolant tanks and barrels|Ferrowake|32x32|5 variants|0|{B}
ENV_055|Tainted ore vein|Ferrowake|32x32|3 variants x 6 frames|0|{B}
ENV_056|Worker bunks and lockers|Ferrowake|32x32|4 variants|1|{B}
ENV_057|Backdrop, forge sky|Ferrowake|1024x256|tileable|0|{B}
ENV_058|Backdrop, foundry spires|Ferrowake|1024x256|tileable, 6 smoke frames|0|{B}
ENV_059|Furnace glow light|Ferrowake|32 to 128|3 sizes|1|{B}
ENV_060|Floor, mossy flagstone|Verdanth|32x32|6 variants|0|{C}
ENV_061|Floor, root laced earth|Verdanth|32x32|6 variants|0|{C}
ENV_062|Floor, shallow water|Verdanth|32x32|8 pieces x 6 frames|1|{B}
ENV_063|Floor, glyph plates|Verdanth|32x32|4 variants x 6 frames|0|{B}
ENV_064|Floor, leaf litter overlay|Verdanth|32x32|4 variants|1|{B}
ENV_065|Floor, edge shadow pieces|Verdanth|32x32|8 pieces|0|{B}
ENV_066|Wall, overgrown ruin stone autotile|Verdanth|32x32|47 tile set|0|{C}
ENV_067|Wall, carved ruin relief|Verdanth|32x32|4 variants|1|{B}
ENV_068|Wall, vine curtain|Verdanth|32x48|3 variants x 6 frames|1|{B}
ENV_069|Wall, collapsed section|Verdanth|32x32|3 variants|1|{B}
ENV_070|Tree trunk border|Verdanth|32x64|4 variants|0|{B}
ENV_071|Door, sealed temple door|Verdanth|64x64|8 frames|1|{B}
ENV_072|Landing pad|Verdanth|64x64|8 frames|0|{S}
ENV_073|Root tangle|Verdanth|32x32|4 variants|0|{S}
ENV_074|Moss and fungus clump|Verdanth|32x32|4 variants x 4 frames|0|{S}
ENV_075|Rubble pile|Verdanth|32x32|4 variants|0|{S}
ENV_076|Ancient statue|Verdanth|32x64|3 variants|1|{B}
ENV_077|Glyph standing stone|Verdanth|32x64|6 frames|1|{B}
ENV_078|Shrine altar|Verdanth|32x32|2 variants|1|{B}
ENV_079|Relic pedestal|Verdanth|32x32|2 states|0|{B}
ENV_080|Hanging vines and canopy|Verdanth|64x64|3 variants x 6 frames|1|{B}
ENV_081|Backdrop, canopy layers|Verdanth|1024x256|3 layers, tileable|0|{B}
ENV_082|Backdrop, sunken ziggurat|Verdanth|512x256|1 sprite|0|{B}
ENV_083|Interaction highlight|All|32x32|6 frames|0|{B}
ENV_084|Wall bump flash|All|32x32|4 frames|0|{B}
ENV_085|Shard glow base|All|32x32|6 frames|0|{B}
ENV_086|Character shadow|All|32x16|1 piece|0|{B}
ENV_087|Darkness and fog mask|All|32x32|16 pieces|2|{B}
ENV_088|Map layout, Temple District hub|Coruscant|32x24 tiles|1 map|0|{B}
ENV_089|Map layout, Jedi Archive interior|Coruscant|24x20 tiles|1 map|0|{B}
ENV_090|Map layout, Lower levels|Coruscant|28x22 tiles|1 map|1|{B}
ENV_091|Map layout, Outer foundries hub|Ferrowake|32x24 tiles|1 map|0|{B}
ENV_092|Map layout, Smelter core|Ferrowake|28x24 tiles|1 map|0|{B}
ENV_093|Map layout, Black market deck|Ferrowake|20x16 tiles|1 map|1|{B}
ENV_094|Map layout, Jungle landing path|Verdanth|32x24 tiles|1 map|0|{B}
ENV_095|Map layout, Sunken temple exterior|Verdanth|28x24 tiles|1 map|0|{B}
ENV_096|Map layout, Temple heart|Verdanth|24x24 tiles|1 map|0|{B}
""")
add("Characters",f"""
CHR_001|Player base body|Player|32x48|4 directions|0|{S}
CHR_002|Player idle|Player|32x48|4 frames x 4 dirs|0|{S}
CHR_003|Player walk cycle|Player|32x48|8 frames x 4 dirs|0|{B}
CHR_004|Player interact and pickup|Player|32x48|4 frames x 3 actions x 4 dirs|0|{B}
CHR_005|Player hurt and down|Player|32x48|3 hurt, 6 down frames|1|{B}
CHR_006|Player combat poses on the map|Player|32x48|5 poses x 4 frames|1|{B}
CHR_007|Player battle sprite|Player|128x160|idle 4, attack 6, cast 6, hurt 3, down 6|1|{B}
CHR_008|Player Force poses|Player|32x48 and 128x160|4 poses x 6 frames|2|{B}
CHR_009|Creator, skin tones|Player|32x48|6 swaps|1|{B}
CHR_010|Creator, hair|Player|32x48|8 styles x 8 colors|1|{B}
CHR_011|Creator, facial hair and marks|Player|32x48|6 variants|2|{B}
CHR_012|Player portrait|Player|128x128|5 expressions|0|{B}
CHR_013|Player portrait, alignment stages|Player|128x128|3 light and 3 dark stages|2|{B}
CHR_014|Jedi Archivist, map sprite|Coruscant|32x48|idle 4, talk 4, walk 8 x 4 dirs|0|{S}
CHR_015|Jedi Archivist, portrait|Coruscant|128x128|4 expressions|0|{B}
CHR_016|Foundry Broker, map sprite|Ferrowake|32x48|idle 4, talk 4, walk 8 x 4 dirs|0|{S}
CHR_017|Foundry Broker, portrait|Ferrowake|128x128|4 expressions|0|{B}
CHR_018|Relic Warden, map sprite|Verdanth|32x64|idle 4, talk 4, walk 8 x 4 dirs|0|{S}
CHR_019|Relic Warden, portrait|Verdanth|128x128|4 expressions|0|{B}
CHR_020|Corrupt Senator|Coruscant|32x48 and 128x128|idle 4, talk 4, walk 8, 4 expressions|1|{B}
CHR_021|Jedi Council Master|Coruscant|32x48 and 128x128|idle 4, talk 4, 4 expressions|1|{B}
CHR_022|Republic trooper guard|Coruscant|32x48|idle 4, walk 8 x 4 dirs, 3 swaps|1|{B}
CHR_023|Temple student|Coruscant|32x40|idle 4, walk 8 x 4 dirs|1|{B}
CHR_024|Lower levels fixer|Coruscant|32x48 and 128x128|idle 4, talk 4, 4 expressions|1|{B}
CHR_025|Street vendor|Coruscant|48x48|idle 6, talk 4|1|{B}
CHR_026|Foundry foreman|Ferrowake|32x48 and 128x128|idle 4, talk 4, 4 expressions|1|{B}
CHR_027|Sleepless worker|Ferrowake|32x48|3 bodies x idle 6|1|{B}
CHR_028|Smuggler bartender|Ferrowake|32x48 and 128x128|idle 4, talk 4, 4 expressions|1|{B}
CHR_029|Sith Empire envoy|Ferrowake|32x48 and 128x128|idle 4, talk 4, 4 expressions|1|{B}
CHR_030|Republic field scholar|Verdanth|32x48 and 128x128|idle 4, talk 4, 4 expressions|1|{B}
CHR_031|Verdanth hermit|Verdanth|32x48 and 128x128|idle 4, talk 4, 4 expressions|1|{B}
CHR_032|Crowd bodies|All|32x48|idle 4, walk 8 x 4 dirs|1|{B}
CHR_033|Archive droid|Coruscant|32x48|idle 4, glide 6 x 4 dirs|1|{B}
CHR_034|Protocol style droid|Coruscant|32x48|idle 4, walk 8 x 4 dirs|1|{B}
CHR_035|Utility droid|All|32x32|idle 4, roll 6 x 4 dirs|1|{B}
CHR_036|Forge worker droid|Ferrowake|48x48|idle 4, walk 8 x 4 dirs|1|{B}
CHR_037|Companion, repair droid|All|32x32|idle 4, walk 6 x 4 dirs|2|{B}
CHR_038|Companion, veteran mercenary|All|32x48, 128x160, 128x128|map 16, battle 19, 4 expressions|2|{B}
CHR_039|Companion, Force sensitive exile|All|32x48, 128x160, 128x128|map 16, battle 19, 4 expressions|2|{B}
CHR_040|Sith Empire trooper|Ferrowake|32x48 map, 128x160 battle|map 16, battle 19|1|{B}
CHR_041|Sith acolyte|Coruscant|32x48 map, 128x160 battle|map 16, battle 19|1|{B}
CHR_042|Bounty hunter|Ferrowake|32x48 map, 128x160 battle|map 16, battle 19|1|{B}
CHR_043|Raider thug|Ferrowake|32x48 map, 128x160 battle|map 16, battle 19, 3 swaps|1|{B}
CHR_044|Rogue forge droid|Ferrowake|48x48 map, 160x160 battle|map 16, battle 19|1|{B}
CHR_045|Cultist of the Crown|Verdanth|32x48 map, 128x160 battle|map 16, battle 19|1|{B}
CHR_046|Shard wraith|Verdanth|32x48 map, 128x160 battle|map 16, battle 19|1|{B}
CHR_047|Root crawler|Verdanth|48x48 map, 160x160 battle|map 16, battle 19|1|{B}
CHR_048|Mist stalker|Verdanth|48x32 map, 160x128 battle|map 16, battle 19|1|{B}
CHR_049|Ancient sentinel|Verdanth|48x64 map, 160x192 battle|map 16, battle 19|1|{B}
CHR_050|Boss, fallen Jedi champion|Coruscant|48x64 map, 192x224 battle|map 16, battle 25|1|{B}
CHR_051|Boss, foundry core warden|Ferrowake|64x96 map, 256x256 battle|map 16, battle 25|1|{B}
CHR_052|Boss, temple heart guardian|Verdanth|64x96 map, 256x256 battle|map 16, battle 25|1|{B}
CHR_053|Boss, the Crown Wraith|All|64x96 map, 256x288 battle|map 16, battle 30|2|{B}
CHR_054|Ambient life, Coruscant|Coruscant|16x16|4 frames each|2|{B}
CHR_055|Ambient life, Ferrowake|Ferrowake|16x16|4 frames each|2|{B}
CHR_056|Ambient life, Verdanth|Verdanth|16x16|4 frames each|2|{B}
""")
add("Ships",f"""
SHP_001|Player ship, side view|All|256x128|idle 4 frames|0|{B}
SHP_002|Player ship, top view|All|64x96|1 sprite, 8 rotations|0|{B}
SHP_003|Landing and takeoff sequence|All|128x128|10 frames each way|1|{B}
SHP_004|Ship interior map|All|20x14 tiles|1 map|1|{B}
SHP_005|Ship interior tileset|All|32x32|about 60 tiles|1|{B}
SHP_006|Cockpit and star chart table|All|256x128|6 frames|1|{B}
SHP_007|Ship upgrade looks|All|256x128|3 variants|2|{B}
SHP_008|Ship paint schemes|All|256x128|4 swaps|2|{B}
SHP_009|Hyperspace tunnel loop|All|256x256|8 frames looping|0|{B}
SHP_010|Jump in and out flash|All|512x288|12 departure, 6 arrival frames|0|{B}
SHP_011|Starfield parallax|All|512x512|3 layers, tileable|0|{B}
SHP_012|Orbit backdrop, Coruscant|Coruscant|512x512|1 sprite, 6 light frames|0|{B}
SHP_013|Orbit backdrop, Ferrowake|Ferrowake|512x512|1 sprite, 6 glow frames|0|{B}
SHP_014|Orbit backdrop, Verdanth|Verdanth|512x512|1 sprite, 6 cloud frames|0|{B}
SHP_015|Republic cruiser|Coruscant|256x128|1 sprite|1|{B}
SHP_016|Republic courier shuttle|Coruscant|96x48|1 sprite|1|{B}
SHP_017|Sith Empire warship|All|256x128|1 sprite|1|{B}
SHP_018|Smuggler freighters|All|128x64|3 variants|1|{B}
SHP_019|Forge tug and cargo barge|Ferrowake|128x64|2 variants|1|{B}
SHP_020|Pirate raider|All|128x64|1 sprite|1|{B}
SHP_021|Civilian speeders|Coruscant|24x12|6 types x 3 colors|0|{S}
SHP_022|Taxi and patrol speeders|Coruscant|24x12|2 types x 4 frames|1|{B}
SHP_023|Heavy cargo hauler|Coruscant|64x24|1 sprite|1|{B}
SHP_024|Orbital dock station|All|512x256|1 sprite, 8 light frames|2|{B}
SHP_025|Space combat player ship|All|64x64|8 rotations|2|{B}
SHP_026|Space combat enemy fighters|All|48x48|3 types x 8 rotations|2|{B}
SHP_027|Space combat projectiles and explosions|All|16x16 to 96x96|4 types|2|{B}
""")
add("Weapons and Gear",f"""
GER_001|Lightsaber hilts|All|32x32 icon, 8x24 in hand|5 designs|1|{B}
GER_002|Lightsaber blade colors|All|8x48|6 swaps|1|{B}
GER_003|Lightsaber ignition and hum|All|16x64|6 ignite, 4 idle frames|1|{B}
GER_004|Vibroblades|All|32x32|3 designs x 2|1|{B}
GER_005|Force pike and staff|All|32x32|2 designs|1|{B}
GER_006|Training sword|Coruscant|32x32|1 sprite|2|{B}
GER_007|Relic blade|Verdanth|32x32|1 sprite, 6 glow frames|2|{B}
GER_008|Sidearm blaster|All|32x32|2 states|1|{B}
GER_009|Heavy pistol and hold out blaster|All|32x32|2 designs|1|{B}
GER_010|Blaster rifle and carbine|All|32x32|3 designs|1|{B}
GER_011|Sniper rifle|All|32x32|1 sprite|2|{B}
GER_012|Scatter gun|All|32x32|1 sprite|2|{B}
GER_013|Bolt caster|All|32x32|1 sprite|2|{B}
GER_014|Thermal detonator and grenades|All|32x32|4 types|1|{B}
GER_015|Stun baton|All|32x32|1 sprite, 4 glow frames|2|{B}
GER_016|Worn layer, tunic and vest|Player|32x48|all body frames|0|{S}
GER_017|Worn layer, trousers and boots|Player|32x48|all body frames|0|{S}
GER_018|Worn layer, belt and holster|Player|32x48|all body frames|1|{B}
GER_019|Worn layer, traveler cloak|Player|32x48|all body frames x 2|1|{B}
GER_020|Worn layer, smuggler jacket|Player|32x48|all body frames|1|{B}
GER_021|Worn layer, Republic officer uniform|Player|32x48|all body frames|1|{B}
GER_022|Worn layer, Jedi style robes|Player|32x48|all body frames|1|{B}
GER_023|Worn layer, Sith style robes|Player|32x48|all body frames|1|{B}
GER_024|Worn layer, padded armor|Player|32x48|all body frames|1|{B}
GER_025|Worn layer, heavy plate armor|Player|32x48|all body frames|2|{B}
GER_026|Worn layer, helmets and masks|Player|32x48|4 designs x all body frames|2|{B}
GER_027|Worn layer, goggles and visor|Player|32x48|all body frames|2|{B}
GER_028|Worn layer, gloves and bracers|Player|32x48|all body frames|2|{B}
GER_029|Worn layer, backpack and satchel|Player|32x48|all body frames|2|{B}
GER_030|Worn layer, energy shield belt|Player|32x48|all body frames, 4 glow frames|2|{B}
GER_031|Medpac|All|32x32|3 icons|1|{B}
GER_032|Stim injector|All|32x32|2 icons|1|{B}
GER_033|Field rations|All|32x32|1 icon|0|{B}
GER_034|Repair kit and energy cell|All|32x32|2 icons|1|{B}
GER_035|Security spike and slicing kit|All|32x32|2 icons|1|{B}
GER_036|Comlink|All|32x32|1 icon|0|{B}
GER_037|Datapad and datachips|All|32x32|2 icons|0|{B}
GER_038|Holocrons|All|32x32|2 designs, 4 glow frames|2|{B}
GER_039|Access passes and keys|All|32x32|3 icons|1|{B}
GER_040|Kyber crystals and raw ore|All|32x32|6 colors|2|{B}
GER_041|Crown shard 1, Temple archive|Coruscant|32x32, 64x64, 128x128|idle glow 6 frames|0|{S}
GER_042|Crown shard 2, foundry|Ferrowake|32x32, 64x64, 128x128|idle glow 6 frames|0|{S}
GER_043|Crown shard 3, temple heart|Verdanth|32x32, 64x64, 128x128|idle glow 6 frames|0|{S}
GER_044|Sundered Crown, assembled|All|128x128|4 states|1|{B}
GER_045|Credit chip and stack|All|32x32|2 sprites|0|{B}
GER_046|Loot containers|All|32x32|4 types x 6 frames|1|{B}
GER_047|Loot bag drop|All|32x32|4 frames|1|{B}
GER_048|Item rarity frames|All|32x32|5 frames|1|{B}
GER_049|Item icons, full set|All|32x32 and 64x64|about 40 icons|0|{B}
""")
add("UI and Menus",f"""
UI_001|Game logo|All|1024x256|1 logo, 1 glow variant|1|{B}
UI_002|Title screen key art|All|1920x1080|1 illustration|1|{B}
UI_003|Pixel fonts|All|font files|3 fonts|0|{C}
UI_004|Window frames|All|48x48|3 themes|0|{C}
UI_005|Buttons|All|3 sizes|4 states|0|{C}
UI_006|Header bar|All|1024x48|3 themes|0|{C}
UI_007|Alignment panel|All|256x48|marker 4 frames|0|{C}
UI_008|Faction emblems|All|32x32|3 emblems|0|{C}
UI_009|Dialogue box|All|nine slice|3 themes, arrow 4 frames|0|{C}
UI_010|Portrait frames|All|144x144|2 sides x 3 themes|0|{B}
UI_011|Dialogue choice tags|All|16x16|6 icons|0|{B}
UI_012|Travel manifest|All|160x200|3 cards x 3 states|0|{C}
UI_013|Galaxy map|All|1024x768|1 screen, 8 route frames|1|{B}
UI_014|Planet icons|All|64x64|9 icons|1|{B}
UI_015|Inventory grid|All|32x32 slot|4 states|1|{C}
UI_016|Equipment screen|All|512x384|1 screen, 10 slot icons|1|{B}
UI_017|Item tooltip|All|nine slice|5 tints|1|{B}
UI_018|Skill icons|All|16x16|6 icons|1|{B}
UI_019|Skill tree nodes|All|32x32|3 states|2|{B}
UI_020|Quest journal|All|512x384|1 screen, 6 icons|1|{B}
UI_021|Message log frame|All|nine slice|6 icons|0|{C}
UI_022|Notification toast|All|256x32|3 styles|0|{B}
UI_023|Interaction prompt|All|16x16|3 icons x 4 frames|0|{B}
UI_024|Map markers|All|16x16|4 icons|1|{B}
UI_025|Minimap|All|128x128|1 frame|2|{B}
UI_026|Cursors|All|32x32|5 cursors|1|{B}
UI_027|Input glyphs|All|16x16|about 20 glyphs|1|{B}
UI_028|Combat turn order bar|All|512x64|1 bar, 4 states|1|{B}
UI_029|Combat action icons|All|24x24|6 icons x 3 states|1|{B}
UI_030|Combat health and shield bars|All|96x12|2 types|1|{B}
UI_031|Damage numbers|All|8x12 per glyph|4 styles|1|{B}
UI_032|Status effect icons|All|16x16|8 icons|1|{B}
UI_033|Target reticle|All|48x48|6 frames|1|{B}
UI_034|Victory, defeat and loot screens|All|512x288|3 screens|1|{B}
UI_035|Pause and settings menu|All|384x384|1 screen|1|{B}
UI_036|Save and load screen|All|384x96|3 slots|1|{B}
UI_037|Game over screen|All|1024x576|1 screen|1|{B}
UI_038|Loading screen|All|256x64|8 spinner frames|2|{B}
UI_039|Credits screen|All|1024x576|1 screen|2|{B}
UI_040|Tutorial hint bubbles|All|nine slice|3 hints|1|{B}
UI_041|Planet title card|All|1024x256|3 cards x 12 frames|1|{B}
UI_042|Favicon and app icon|All|32x32 and 512x512|2 sizes|1|{B}
UI_043|Social preview and store banner|All|1200x630|1 banner|2|{B}
UI_044|Screenshot frame|All|1920x1080|1 template|2|{B}
""")
add("FX and Animation",f"""
FX_001|Ambient, speeder traffic|Coruscant|64x16|6 frames looping|0|{C}
FX_002|Ambient, forge embers|Ferrowake|8x8|4 sizes x 4 frames|0|{C}
FX_003|Ambient, jungle mist|Verdanth|128x64|tileable, 2 layers|0|{C}
FX_004|Ambient, falling ash|Ferrowake|8x8|4 frames|1|{B}
FX_005|Ambient, spore motes|Verdanth|8x8|6 frames|1|{B}
FX_006|Ambient, rain|Verdanth|32x32|6 frames|1|{B}
FX_007|Ambient, steam vents|Coruscant|16x32|8 frames|1|{B}
FX_008|Ambient, dust motes in sunbeams|Coruscant|64x128|6 frames|1|{B}
FX_009|Ambient, holo flicker|All|32x32|4 frames|1|{B}
FX_010|Ambient, neon sign buzz|Coruscant|32x16|4 frames|1|{B}
FX_011|Ambient, lava glow pulse|Ferrowake|32x32|6 frames|1|{B}
FX_012|Ambient, fireflies and bugs|Verdanth|8x8|6 frames|2|{B}
FX_013|Day and night tint|All|full screen|4 tints x 3 planets|2|{B}
FX_014|Vignette and light cones|All|full screen|3 overlays|1|{B}
FX_015|Screen shake and flash presets|All|full screen|3 presets|1|{B}
FX_016|Idle, sway and blink|All|32x48|4 to 6 frames each|0|{C}
FX_017|Idle, Warden tail flick|Ferrowake|32x48|6 frames|0|{C}
FX_018|Player walk dust|All|16x16|4 frames|1|{B}
FX_019|Footstep splash|Verdanth|16x16|4 frames|1|{B}
FX_020|Interact highlight|All|32x32|6 frames|0|{C}
FX_021|Shard pickup burst|All|96x96|12 frames|0|{B}
FX_022|Shard glow aura|All|64x64|3 colors x 6 frames|0|{B}
FX_023|Alignment shift flash|All|full screen|2 overlays, 8 frames|0|{B}
FX_024|Credits gain sparkle|All|32x32|6 frames|0|{B}
FX_025|Blaster bolt|All|16x8|3 colors x 4 parts|1|{B}
FX_026|Lightsaber swing arcs|All|64x64|6 colors x 6 frames|1|{B}
FX_027|Lightsaber clash|All|48x48|6 frames|1|{B}
FX_028|Force push|All|96x96|8 frames|1|{B}
FX_029|Force pull|All|96x96|8 frames|1|{B}
FX_030|Force lightning style power|All|128x64|8 frames|2|{B}
FX_031|Force heal|All|64x96|8 frames|2|{B}
FX_032|Mind influence|All|64x64|8 frames|2|{B}
FX_033|Force barrier|All|96x96|8 frames|2|{B}
FX_034|Explosions|All|32x32 to 96x96|3 sizes x 10 frames|1|{B}
FX_035|Hit sparks and impact marks|All|16x16|3 types x 4 frames|1|{B}
FX_036|Stun and ion effects|All|32x32|6 frames|1|{B}
FX_037|Smoke grenade cloud|All|64x64|8 frames|2|{B}
FX_038|Death and defeat dissolve|All|32x48|8 frames|1|{B}
FX_039|Level up burst|All|96x96|10 frames|1|{B}
FX_040|Door open and close|All|32x32|3 styles x 6 frames|1|{B}
FX_041|Hyperspace streaks|All|full screen|8 frames looping|0|{B}
FX_042|Planet arrival transition|All|full screen|3 transitions x 12 frames|0|{B}
FX_043|Scene fade and iris wipes|All|full screen|2 transitions|1|{B}
FX_044|Dialogue text effects|All|code plus overlay|3 effects|1|{B}
FX_045|Crown assembly cinematic|All|full screen|30 frames|2|{B}
""")
add("Audio",f"""
AUD_001|Music, title theme|All|2 to 3 min loop|1 track|1|{B}
AUD_002|Music, Coruscant exploration|Coruscant|2 to 4 min loop|1 track|0|{B}
AUD_003|Music, Ferrowake exploration|Ferrowake|2 to 4 min loop|1 track|0|{B}
AUD_004|Music, Verdanth exploration|Verdanth|2 to 4 min loop|1 track|0|{B}
AUD_005|Music, hyperspace travel|All|1 min loop|1 track|0|{B}
AUD_006|Music, tense dialogue|All|1 to 2 min loop|1 track|1|{B}
AUD_007|Music, standard combat|All|2 min loop|1 track|1|{B}
AUD_008|Music, boss combat|All|2 min loop|4 tracks|1|{B}
AUD_009|Music, victory and defeat stingers|All|5 to 10 sec|2 stingers|1|{B}
AUD_010|Music, light and dark alignment themes|All|1 min loop|2 layers|2|{B}
AUD_011|Music, Crown climax|All|3 min|1 track|2|{B}
AUD_012|Ambience beds|All|30 sec loops|5 loops|0|{B}
AUD_013|Footsteps by surface|All|short|6 surfaces x 4 variants|0|{B}
AUD_014|UI sounds|All|short|8 sounds|0|{B}
AUD_015|Dialogue blips|All|short|6 blip sets|1|{B}
AUD_016|Shard sounds|All|short|3 sets|0|{B}
AUD_017|Alignment shift stingers|All|1 to 2 sec|2 stingers|0|{B}
AUD_018|Ship sounds|All|short to medium|5 sounds|0|{B}
AUD_019|Door and machinery sounds|All|short|8 sounds|1|{B}
AUD_020|Lightsaber sounds|All|short|5 sounds|1|{B}
AUD_021|Blaster sounds|All|short|about 10 sounds|1|{B}
AUD_022|Force power sounds|All|short|5 sounds|1|{B}
AUD_023|Creature and droid sounds|All|short|about 12 sounds|1|{B}
AUD_024|Combat hits and deaths|All|short|about 8 sounds|1|{B}
AUD_025|Loot and credits sounds|All|short|4 sounds|1|{B}
AUD_026|Level up and quest complete|All|2 to 3 sec|2 stingers|1|{B}
""")
with open(".claude/art/asset_list.csv","w",newline="") as f:
    w=csv.writer(f);w.writerow(["Category"]+H);w.writerows(rows)
from collections import Counter
print(len(rows),Counter(r[6] for r in rows))
