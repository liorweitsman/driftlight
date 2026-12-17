class_name BuildInfo
## Which build is running, shown small on the start screen so players can tell whether an update is live.
## The CI workflows overwrite STAMP with the commit and date before exporting; "dev" means a local run.

const STAMP: String = "dev"


## The text shown on screen.
static func label() -> String:
	return "Build " + STAMP
