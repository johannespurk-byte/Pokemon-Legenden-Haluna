@ Island cafe in every Haluna Pokemon Center and the island stall in the Marts
@ (layouts from tools/haluna_ui/island_interiors.py, placed by tools/haluna_map/build_maps.py).

HalunaCafe_EventScript_Barista::
	lock
	faceplayer
	message HalunaCafe_Text_Welcome
	waitmessage
	pokemart HalunaCafe_Items
	msgbox HalunaCafe_Text_Bye, MSGBOX_DEFAULT
	release
	end

	.align 2
HalunaCafe_Items:
	.2byte ITEM_FRESH_WATER
	.2byte ITEM_SODA_POP
	.2byte ITEM_LEMONADE
	.2byte ITEM_MOOMOO_MILK
	pokemartlistend

HalunaCafe_Text_Welcome:
	.string "Aloha! Welcome to the Island Café.\n"
	.string "Fancy something cool to drink?$"

HalunaCafe_Text_Bye:
	.string "Mahalo! Your Pokémon will love it.$"

HalunaStall_Text_Welcome:
	.string "Island specialities! You'll only find\n"
	.string "these here on this island.$"

HalunaStall_Text_Bye:
	.string "Mahalo! Good luck on your journey!$"
