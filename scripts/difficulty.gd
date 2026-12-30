class_name Difficulty
extends Resource
## One difficulty. Layout and enemy differences live in levels/grove_<index>.json;
## these are the numbers that change how Chapter One plays.

@export var index := 1
@export var title := "Adventure"
@export var tagline := ""
@export_multiline var lines := ""
@export var colour := Color.WHITE

@export_group("The courier")
@export var hearts := 3
@export var coyote := 0.10        ## seconds after leaving a ledge that a jump still works
@export var buffer := 0.12        ## seconds a jump pressed early is remembered
@export var ledge_grace := 8.0    ## how far past a ledge end the feet still find it
@export var restart_page := false ## out of hearts sends you to the start of the page

@export_group("The Acorn King")
@export var boss_leaps := 2       ## leaps before he is dizzy
@export var boss_dizzy := 2.0
@export var boss_wave := 340.0    ## shockwave speed
@export var boss_acorns := 0      ## acorns thrown after each landing
@export var boss_echo := false    ## a second shockwave follows the first
