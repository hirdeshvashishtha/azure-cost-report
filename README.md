# Azure Cost Report

Analyze an Azure Cost Management CSV export locally. The tool groups costs by a selected column and keeps currencies separate. It uses Python's standard library and makes no cloud API calls.

## Quick start

Requires Python 3.11+.

```bash
git clone https://github.com/hirdeshvashishtha/azure-cost-report.git
cd azure-cost-report
python src/azure_cost_report.py examples/cost.csv
python src/azure_cost_report.py examples/cost.csv --group ServiceName --budget 20 --currency USD
```

On Windows use `py` if your Python executable is named that way.

## Input

Export cost details from Azure Cost Management as CSV. The reader accepts `CostInBillingCurrency`, `PreTaxCost` or `Cost` for cost and `BillingCurrency` or `Currency` for currency. The default group column is `ServiceName`. Use `--group ResourceGroupName` if that column exists in your export. Confirm the export's cost basis and currency before comparing reports.

## Output and exit codes

JSON is printed to stdout. Exit code 0 means success, 1 means invalid input and 2 means the selected currency exceeded the supplied budget. Budgets are optional and apply to one currency. Redirect output to a file if needed.

Cost exports may contain sensitive resource information. Keep real exports outside this repository.

## Tests

```bash
PYTHONPATH=src python -m unittest discover -s tests
```

On PowerShell set `$env:PYTHONPATH = 'src'` before running the test command.

## License

MIT
