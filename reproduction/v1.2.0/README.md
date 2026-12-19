# Reproduction data for ammonia safety portfolios v1.2.0

Companion dataset and verification code for *Risk-based screening and cost optimization of standard safety portfolios across ammonia supply scales*.

Run with Python 3.11 or later and NumPy. From the extracted release directory:

    python -m pip install -r requirements.txt
    python verify_results.py --output verified_results.json

The script checks the file hashes, tests both receptor limits on all 42,336 high-flow matched conditions, and computes eligible assignments for the stored one-, three- and seven-portfolio catalogues. Expected results are 1,023 attainable conditions and a 35.7% mean included-cost reduction from one to three portfolios. The 264-condition three- versus four-measure cost comparison is also verified.

Held-out checks compare fixed catalogue assignments to all 32 evaluated combinations at each lower flow (288/384 low and 192/384 intermediate) and check the 384 high-flow original-inventory risk bounds. The 96-combination lower-flow screening menu and the separate 210 m changed-inventory checks are outside this transfer replay.

The high-flow NPZ contains calculated receptor-risk bases, index mappings, receptor-risk increments and eligible-pair aggregate costs in thousands of USD. The price vector follows the order of eligible pairs in the condition-by-portfolio array. The CSVs contain calculated risks and aggregate costs for the held-out analyses. Author-generated figure inputs are provided in figure_data/ for the principal screening and catalogue displays.

The verification starts from derived risk and cost data and assigns fixed catalogue memberships. Source and dispersion runs, raw site records, third-party observation files, quote-level cost inputs and the internal simulation environment are outside this archive. The earlier v1.1.0 dataset remains available at https://doi.org/10.5281/zenodo.25114459.

The authors' original materials are distributed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).

