import json, importlib, runpy, sys, traceback
from pathlib import Path
from typing import Any, Dict, List, Optional
from .context import runtime_context

# -- Exported Methods --

def translate(json_str: str, projects_directory: str) -> Any:
	"""Translate a request to a project's action defined in its profile.

	Args:
		json_str: JSON message
		projects_directory: Directory containing all projects

	Returns:
		For callable actions: the callable's return value
		For script actions: None (module executed as __main__)

	Raises:
		ValueError: If required fields are missing/invalid
		FileNotFoundError: If the project's profile.json or source_directory is missing
	"""
	try:
		message = json.loads(json_str)

		project = message.get("project")
		if not project:
			raise ValueError("Message missing required 'project' field")

		projects_path = Path(projects_directory).resolve()
		profile = _load_project_profile(projects_path, project)

		versions = profile.get("versions")
		if not isinstance(versions, dict) or not versions:
			raise ValueError(f"'versions' missing or empty in profile for {project!r}")

		version = message.get("version") or profile.get("default_version")
		if not version:
			raise ValueError("No 'version' provided and no 'default_version' set in profile")
		if version not in versions:
			raise ValueError(f"Unknown version {version!r} for {project!r}")

		versioned_project: Dict[str, Any] = versions[version]

		source_directory = versioned_project.get("source_directory")
		if not source_directory:
			raise ValueError(f"'source_directory' missing for project {project!r} version {version!r}")
		source_path = projects_path / project / source_directory
		if not source_path.exists():
			raise FileNotFoundError(f"source_directory does not exist: {source_path}")

		links = versioned_project.get("links") or None
		if links is not None and not isinstance(links, dict):
			raise ValueError("'links' must be a mapping of {target: link}")

		actions = versioned_project.get("actions")
		if not isinstance(actions, list) or not actions:
			raise ValueError(f"No 'actions' defined for project {project!r} version {version!r}")

		import_directories = versioned_project.get("import_directories")
		if import_directories is not None:
			if not (isinstance(import_directories, list) and all(isinstance(x, str) for x in import_directories)):
				raise ValueError("'import_directories' must be a list of strings")

		requested_action: Optional[str] = message.get("action")
		default_action: Optional[str] = versioned_project.get("default_action")
		chosen_name = requested_action or default_action
		if not chosen_name:
			raise ValueError("No 'action' provided and no 'default_action' set in profile")

		action = _find_action(actions, chosen_name)

		# validate action
		a_type = action.get("type")
		mod_name = action.get("module")
		if a_type not in {"script", "callable"}:
			raise ValueError(f"Action {chosen_name!r} has invalid 'type': {a_type!r}")
		if not isinstance(mod_name, str) or not mod_name:
			raise ValueError(f"Action {chosen_name!r} missing valid 'module'")

		# args by action type
		args = message.get("args") or None
	except Exception as e:
		traceback.print_exc()
		raise

	with runtime_context(source_path=source_path, links=links, argv=args, import_directories=import_directories):
		# avoid reuse of cached modules
		importlib.invalidate_caches()
		sys.modules.pop(mod_name, None)

		if a_type == "script":
			runpy.run_module(mod_name, run_name="__main__", alter_sys=True)
			return None
		else:
			call_name = action.get("call")
			if not isinstance(call_name, str) or not call_name:
				raise ValueError(f"Callable action {chosen_name!r} missing 'call' name")
			target = f"{mod_name}:{call_name}"
			fn = _import_callable(source_path, target)
			return fn(args) if args is not None else fn()


# -- Private Methods --

def _load_project_profile(projects_path: Path, project: str) -> Dict[str, Any]:
	"""Loads a project's profile.json.

	Args:
		projects_path: Path containing all projects
		project: Name of the project (directory under projects_path)

	Returns:
		Parsed profile.json as a dict

	Raises:
		FileNotFoundError: If profile.json does not exist
	"""
	profile_path = projects_path / project / "profile.json"
	if not profile_path.is_file():
		raise FileNotFoundError(f"No profile for project {project!r} at {profile_path}")
	return json.loads(profile_path.read_text(encoding="utf-8"))


def _find_action(actions: List[Dict[str, Any]], name: str) -> Dict[str, Any]:
	"""Find an action dict by its 'name' field."""
	for a in actions:
		if a.get("name") == name:
			return a
	raise ValueError(f"Action {name!r} not found in profile")


def _import_callable(base_path: Path, target: str):
	"""Import a callable specified by 'module:function'."""
	if ":" not in target:
		raise ValueError(f"Invalid target {target!r} (expected 'module:function')")
	mod_name, func_name = target.split(":", 1)
	mod = importlib.import_module(mod_name)
	try:
		return getattr(mod, func_name)
	except AttributeError as e:
		raise AttributeError(
			f"Function {func_name!r} not found in module {mod_name!r} (base_path={base_path})"
		) from e
