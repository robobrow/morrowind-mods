------------------------------
         Stinkers 3.0
         The Bath Mod

      Cleaned by kid1293
------------------------------


What:
----
You now have to clean yourself to interact with other people.
You can buy a Bathing Soap from Arille in Seyda Neen, or from
some of the other traders on Vvardenfell, and just wash the dirt
off in a river or lake. The soap lasts forever.

If you dont wash you will get a penalty in Personality and after
a few days you begin to stink and get Weakness To Common Disease.
The penalty gets more and more severe and eventually you will
catch a disease. This is almost as Stinkers V1.

You can also go to a bath house to get clean. They are in all
major cities and many places holds a bath tub for you to use.
In all those places you can use special soaps (sold nearby)
to get a bonus in Personality and something more. It's like
a scented soap or a deodorant. You may use your 'non-scented'
Bathing Soap as well.

You just use the bathtub, shower or telvanni crystal and choose
a soap from the menu. The bath will remove the soap if it's a
special 'scented' soap.

The House Baths give additional bonuses (see further down).


How:
---
Open the archive and copy the Data Files directory in the file
to your Morrowind directory on your drive. Say Yes to overwrite.

Check the file "Stinkers 3.0.esp" in your launcher.

The file "Stinkers 3.0 - Modders Resource.esp" should NOT be
checked unless you want to merge it with another file.
It uses resources from Stinkers 3.0 but without the scripts
so you can fill your own mod with bath tubs but they will do
nothing until you load "Stinkers 3.0.esp" AFTER your mod.


Why:
---
I've liked this mod for a long time, even if it's not perfect.
It goes well with 'Necessities of Morrowind', so I decided to
fix a few things and make it, so to speak, 'clean'.
One thing led to another and very soon I realized there had to
be a major change to the mod.


Changes:
-------
First thing was the Balmore bath house. It wasn't lined up with
the rest of the city. (the curse of being square...). 
So I lined it up and I liked what I saw.

While I was in the editor I saw all kinds of freaky landscape
changes. Those were next to go.

Then it was all the dirty cells that were touched by ambitious
modders. I tried to remove them all but I know there still are
some borderline cases I couldn't change.

Now I looked for dirt everywhere! I checked doors, statics,
activators and globals for redundant names and removed / changed
them to something already in the game. (why have a door named
'my_door_something' with nothing new on it / not even used ?)

Hmm - I decided to unify all the IDs since they were all over the
place. I changed IDs (statics, activators, misc, ingredients,
scripts and IN scripts (more than 2000 occurences!!)) to be more
consistent and now they all start with S3_ !!
No more hanging your tag out to show who did what. It was needed!

Now the real treat - the scripts!

First I removed 'Body Odor' penalty from V1. I thought it was
enough with 'Lack of Bathing' penalty from V2. (or was it V1.3?)

Strange to keep the old penalties and add another set just to
force the player to bath in a bath house. You could end up with
an enormous penalty in personality... What I really wanted
to do was to get rid of the MUST BATH IN A BATH HOUSE.
I do not like mods who force things upon me. I could turn it off
but then I couldn't use the bath houses!

So back with the odors and rewrite the scripts. I came up with a
compromise when using heavier penalties in the V1 script and remove
the 'Lack of Bathing' from v2. Now you get really smelly but you
can wash it off by yourself if you want.

Then I made 'Dirtiness' (Weakness to Common Disease) from V1 much
more severe. It now kicks in when you begin to stink (after 4 days)
and you WILL catch a random common disease after 30 days.

I made mud bath have a separate penalty just to make sure it didn't
get mixed up with the usual Body Odor. There is a catch with this.
If you don't bathe for 30 days after a mud bath you will have a
hefty 66 points penalty to your personality and you will get sick!
But on the other hand: Mud bath plus no washing for 30 days should
really put the spotlight on you. Now it does.

The point is that I could make all changes into ONE global script!

It grew larger, I had to weed out a few quirks that could be
used as a cheat. (Never-ending mud bath/massage bonus)

While I was at it I edited the bath house scripts. There was a bug
forcing me to use the same sort of soap again if I had it in my
inventory. Now they work as planned.

...and yes, I changed the soap menus to include the Bathing Soap
so I had to remove 'Tigers Tail Soap' to make room in the menus.
This way you don't have to go from, let's say, Ald-ruhn to Balmora
just to bathe in a river, and you can get the different Houses
benefits even with your old trusty soap! 

Still here?

Removed the in-game possibilities to turn bathing on/off, since
there was no need to go to a bath house anymore, and I removed
messages on/off. If you wanted to change them you had to travel
to Seyda Neen every time.

Trimmed down the messages. They were too many!

OK! If you drop your 'non-scented' Bathing Soap to the ground and
pick it up again, you get a choice to turn getting dirty on/off
and warnings from being dirty on/off.
If you disable getting dirty, you will not get any penalties -
and you will not stink - this makes it possible to talk to people
if you really need to.
You still get the benefits from 'scented' soaps and bath houses.
It's a bit of a cheat, but there you have it.
You have a soap, don't you?


Bonuses:
-------
I wanted the bonuses to be more useful. Who wants Jump 5 points?
This is what I came up with. All 'scented' soaps fortifies
personality since that's what you lose if you are dirty.

Soaps

Bathing Soap	-	No bonus
Star Ice	-	Fortify Personality 5, Resist Frost 40
Moonflower	-	Fortify Personality 5, Night Eye 20
Sea Breeze	-	Fortify Personality 5, Water Walking
Divine		-	Fortify Personality 5, Sanctuary 10
Ocean Deep	-	Fortify Personality 5, Water Breathing
Midnight Musk	-	Fortify Personality 5, Chameleon 20
Resolve		-	Fortify Personality 5, Reflect 10

Baths

Bath Tub	-	No Bonus
Hlaalu Bath	-	Fortify Agility 10, Fortify Speed 10
Redoran Bath	-	Fortify Endurance 10, Fortify Strength 10
Molag Mar Bath	-	Fortify Endurance 10, Fortify Attack 20
Telvanni Bath	-	Fortify Intelligence 10, Resist Magica 40
Tel Fyr Bath	-	Fortify Intelligence 10, Spell Absorption 40
Mud Bath	-	Cure Common Disease/Cure Blight Disease if you're sick
			Restore Health 1, Fortify Health 20
Massage		-	Fortify Fatigue 20, Fortify Speed 5, Fortify Agility 5
			Fortify Endurance 5


Dialog:
------
Put some greetings on 3 new merchants to make them sell soap
even if you stink. (Dagon Fel, Ald-ruhn and Tel Aruhn)
Two new greetings on Mud Bath ticket seller, in case you have
a disease. Since mud bath cures diseases I had to fix this one.
Didn't touch anything else. Caius Cosades still won't give you
orders if you stink.

  (from the v2 read me)
  ---------------------
  NPC Reactions to your "Dirty" Level vary according to your clothing,
  personality, and reputation. After all, you cannot address someone as
  being a beggar when he is in extravagant clothing or armor, neither
  can you not show some level of respect to a hero well-known all over
  Morrowind.

  As a result, low-level characters will have to take care more often to
  their hygiene than high-end heroes.

  All in all, there are more than 100 dialogue responses to reflect all
  the above.


  (from the v2 read me)
  ---------------------
  NEW IN v1.3:
  You cannot clean yourself by taking a mud bath! The mud bath will
  boost you in health-related areas, but will actually make you MORE
  dirty than you were before, so you have to wash after mudbathing!
  No need for soap to get into mudbath, just click and enter.

  NEW IN v2.0:
  Entire mod extensively re-balanced.
  Spelling and grammar completely edited.
  All added NPCs now have unique names, no mysterious people named "Bather".
  New soapsellers, and the "Stinkers Patch" is incorporated.
  The Healing Bath of Mournhold now matches the rest of the city.
  The "Bathing Soap" and the "Resolve" scented soap now have unique textures.
  All soaps now have unique icons.
  The scented soaps, and special baths have all had their effects rebalanced.


...and finally:
--------------
Kept the mod as an ordinary mod instead of master file. It was to
make it easier to 'stinkify' your own mod. Just remember to load
Stinkers 3.0.esp after any other mod that uses the resources!


Thanks to all who contributed to this amazingly funny mod!
---------------------------------------------------------
That means (AFAIK) Gaius Atrius, Evilgreebo, Sisco and grVulture.
The mod is using resources from Gaius Atrius and Korana.
There's probably a whole bunch of people requesting, inspiring
and in general contributing to the origins of this fantastic mod.
I can't name you all but you are not forgotten!
