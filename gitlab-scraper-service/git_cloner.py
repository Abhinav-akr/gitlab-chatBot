"""
Git repository cloner module for downloading GitLab handbook repository.
"""

import os
import logging
import shutil
from typing import Optional
from git import Repo, GitCommandError
from config import HANDBOOK_REPO_URL, HANDBOOK_CLONE_DIR


class GitCloner:
    """Handle cloning and updating of GitLab handbook repository."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.repo_url = HANDBOOK_REPO_URL
        self.clone_dir = HANDBOOK_CLONE_DIR
        self.repo_path = os.path.abspath(self.clone_dir)
    
    def clone_or_update_repo(self) -> bool:
        """
        Clone the repository if it doesn't exist, or update if it does.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            if os.path.exists(self.repo_path):
                return self._update_existing_repo()
            else:
                return self._clone_new_repo()
                
        except Exception as e:
            self.logger.error(f"Error with repository operations: {e}")
            return False
    
    def _clone_new_repo(self) -> bool:
        """Clone the repository for the first time."""
        try:
            self.logger.info(f"Cloning repository from {self.repo_url}...")
            Repo.clone_from(self.repo_url, self.repo_path, depth=1)
            self.logger.info(f"Successfully cloned repository to {self.repo_path}")
            return True
            
        except GitCommandError as e:
            self.logger.error(f"Git command error during clone: {e}")
            return False
        except Exception as e:
            self.logger.error(f"Unexpected error during clone: {e}")
            return False
    
    def _update_existing_repo(self) -> bool:
        """Update existing repository."""
        try:
            self.logger.info(f"Updating existing repository at {self.repo_path}...")
            repo = Repo(self.repo_path)
            
            # Check if it's a valid git repository
            if repo.bare:
                self.logger.error("Repository is bare, cannot update")
                return False
            
            # Pull latest changes
            origin = repo.remotes.origin
            origin.pull()
            
            self.logger.info("Successfully updated repository")
            return True
            
        except GitCommandError as e:
            self.logger.error(f"Git command error during update: {e}")
            # If update fails, try to re-clone
            return self._force_reclone()
        except Exception as e:
            self.logger.error(f"Unexpected error during update: {e}")
            return self._force_reclone()
    
    def _force_reclone(self) -> bool:
        """Remove existing directory and clone fresh."""
        try:
            self.logger.warning("Attempting to re-clone repository...")
            if os.path.exists(self.repo_path):
                shutil.rmtree(self.repo_path)
            return self._clone_new_repo()
            
        except Exception as e:
            self.logger.error(f"Error during force re-clone: {e}")
            return False
    
    def get_repo_info(self) -> Optional[dict]:
        """Get information about the cloned repository."""
        try:
            if not os.path.exists(self.repo_path):
                return None
            
            repo = Repo(self.repo_path)
            
            # Get latest commit info
            latest_commit = repo.head.commit
            
            return {
                'repo_path': self.repo_path,
                'latest_commit_hash': latest_commit.hexsha[:8],
                'latest_commit_date': latest_commit.committed_datetime.isoformat(),
                'latest_commit_message': latest_commit.message.strip(),
                'branch': repo.active_branch.name if not repo.head.is_detached else 'detached',
                'remote_url': repo.remotes.origin.url
            }
            
        except Exception as e:
            self.logger.error(f"Error getting repository info: {e}")
            return None
    
    def cleanup_repo(self) -> bool:
        """Remove the cloned repository directory."""
        try:
            if os.path.exists(self.repo_path):
                shutil.rmtree(self.repo_path)
                self.logger.info(f"Cleaned up repository at {self.repo_path}")
                return True
            return True
            
        except Exception as e:
            self.logger.error(f"Error cleaning up repository: {e}")
            return False
