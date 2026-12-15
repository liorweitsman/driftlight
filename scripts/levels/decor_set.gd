class_name DecorSet
extends Resource
## The scenery an area scatters along its platforms (see Room._scatter_decor). List a picture
## more than once to make it more common.

## Pieces that stand on top of ground (bushes, grass, rocks). Their bottom edge sits on the grass.
@export var ground: Array[Texture2D] = []
## Pieces that hang under ledges and ceilings (vines). Their top edge touches the rock.
@export var hanging: Array[Texture2D] = []
## Chance (0 to 1) that an open ground cell gets a piece.
@export var ground_chance: float = 0.4
## Chance (0 to 1) that an open ceiling cell gets a hanging piece.
@export var hanging_chance: float = 0.3
## How far pieces may shift sideways from the cell's center (world units).
@export var jitter: float = 5.0
## How deep ground pieces sink into the grass so they look planted (world units).
@export var sink: float = 3.0
## Scale the pictures are shown at (they are drawn at 4x).
@export var art_scale: float = 0.25
@export_group("Trees")
## Big trees planted behind the ground (their roots sink into it), spaced apart.
@export var trees: Array[Texture2D] = []
## Chance (0 to 1) that an open ground cell with room above gets a tree (when far enough from the last).
@export var tree_chance: float = 0.25
## Fewest tiles between two trees.
@export var tree_spacing: int = 7
## Open tiles needed above the ground for a tree to fit.
@export var tree_clearance: int = 5
## How deep tree roots sink into the ground (world units).
@export var tree_sink: float = 5.0
