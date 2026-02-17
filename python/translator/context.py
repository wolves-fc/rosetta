import os, sys, traceback
from contextlib import contextmanager
from pathlib import Path
from typing import Dict, Optional, List

# -- Exported Context Manager --

@contextmanager
def runtime_context(
	source_path: Path,
	argv: Optional[list[str]] = None,
	import_directories: Optional[list[str]] = None,
	links: Optional[Dict[str, str]] = None,
):
	"""Sets up a temporary runtime environment for a translation. This environment is not thread safe.

    Args:
        source_path: Directory to treat as the working directory
        argv: Optional sys.argv replacement while inside the context
        links: Optional mapping of {target: link} to create symlinks. Paths may be absolute or relative to source_path
        import_directories: Optional list of directories to prepend to sys.path. Paths may be absolute or relative to 
			source_path

    Yields:
        Execution continues inside the configured runtime environment

    Raises:
        RuntimeError: If a mapping target does not exist, a mapping link already exists, or an import_directories entry 
			does not exist
        SystemExit: If user code inside the context calls os._exit
    """
	def _os_exit_override(status):
		"""Override os._exit with sys.exit.

		Args:
			status: exit number/status code
		
		Raises:
        	SystemExit: If this method is called then this is raised
		"""
		raise SystemExit(status)
	
	created_links: List[Path] = []
	created_directories: List[Path] = []
	original_argv = sys.argv
	original_cwd = Path.cwd()
	original_os_exit = os._exit
	import_paths = [source_path]

	os._exit = _os_exit_override

	try:
		# set the working directory to the source path
		os.chdir(source_path)

		# set sys argv
		if argv is not None:
			sys.argv = argv

		# create symlinks and parent directories if they do not exist
		if links is not None:
			for target, link in links.items():
				# resolve target and link paths (absolute or relative to source_path)
				target_path = (source_path / target).resolve() if not Path(target).is_absolute() else Path(target).resolve()
				link_path = (source_path / link).resolve() if not Path(link).is_absolute() else Path(link).resolve()

				if not target_path.exists():
					raise RuntimeError(f"Mapping target does not exist: {target_path}")

				if link_path.exists() or link_path.is_symlink():
					raise RuntimeError(f"Mapping link already exists: {link_path}")

				# track missing directories - deep to shallow order
				missing_directories: list[Path] = []
				current_path = link_path.parent
				while not current_path.exists():
					missing_directories.append(current_path)
					next_path = current_path.parent
					# break if we reach the root of the path
					if next_path == current_path:
						break
					current_path = next_path

				# create directories - shallow to deep order
				for directory in reversed(missing_directories):
					directory.mkdir(exist_ok=True)
					created_directories.append(directory)

				# create the symlink
				os.symlink(target_path, link_path, target_is_directory=target_path.is_dir())
				created_links.append(link_path)

		# get paths for import directories
		if import_directories is not None:
			for import_directory in import_directories:
				import_path = (source_path / import_directory).resolve() if not Path(import_directory).is_absolute() else Path(import_directory).resolve()

				if not import_path.exists():
					raise RuntimeError(f"Import path does not exist: {import_path}")
				
				import_paths.append(import_path)
		
		# add import paths to sys path
		for import_path in reversed(import_paths):	
			if import_path not in sys.path:
				sys.path.insert(0, str(import_path))
		
		# yield until the context is ended
		yield
	except Exception as e:
		traceback.print_exc()
		raise
	finally:
		# restore argv
		try:
			sys.argv = original_argv
		except Exception:
			pass
		# restore cwd
		os.chdir(original_cwd)
		# restore os._exit
		os._exit = original_os_exit

		# unlink created links
		for link in created_links:
			try:
				if link.is_symlink():
					link.unlink()
			except Exception:
				pass

		# delete created directories if they are empty
		for directory in reversed(created_directories):
			try:
				if directory.exists() and not any(directory.iterdir()):
					directory.rmdir()
			except Exception:
				pass
		
		# remove import paths from sys.path
		for import_path in import_paths:
			try:
				sys.path.remove(str(import_path))
			except ValueError:
				pass