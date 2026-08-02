# =============================================================================
# MAKEFILE — Project Shortcuts
# Think of this as a remote control for your project.
# Instead of typing long commands, you can just type 'make load' or 'make test'.
# =============================================================================

.PHONY: load ratios test report dashboard api clean

# Load all 12 Excel files into the SQLite database
load:
	python src/etl/sprint1_loader.py

# Run the ratio engine to calculate all 50+ financial KPIs
ratios:
	python src/analytics/ratios.py

# Run all automated tests to check if the code works properly
test:
	pytest tests/ --html=reports/pytest_report.html

# Generate the PDF reports for companies and sectors
report:
	python src/reports/portfolio_report.py

# Start the interactive Streamlit web dashboard
dashboard:
	streamlit run src/dashboard/app.py

# Start the FastAPI web server for the REST API
api:
	uvicorn src.api.main:app --port 8000

# Clean up temporary Python files (like cache files)
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -name "*.pyc" -delete
	echo "Cleaned up temporary files!"
