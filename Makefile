.PHONY: install-hooks

install-hooks:
	@echo "Installing pre-commit hook..."
	@ln -sf ../../tools/pre-commit .git/hooks/pre-commit
	@echo "Hook installed. It will run automatically before every commit."
	@[ -x tools/pre-commit ] || chmod +x tools/pre-commit
