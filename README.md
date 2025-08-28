
# tex_journal_util

Python utility for formatting and managing references and journal names in LaTeX manuscripts.

## Features
- Unify journal names in BibTeX files to abbreviations
- Fix non-ASCII characters (such as dashes) in BibTeX files
- Create, update, and save journal abbreviation dictionaries to unify journal abbreviations
- Replace [num] citation in LaTeX manuscripts with BibTeX keys like `\cite` commands 
  - Link reference list and BibTeX entry titles using fuzzy matching
- Example Jupyter Notebook demonstrating the workflow

## File Structure
- `tex_cite_processor.py`: Main processing class
- `examples/`: Sample data and notebook
	- `bibliography_raw.bib`: Original BibTeX file
	- `bibliography_aligned.bib`: Formatted BibTeX file
	- `journal_abbr_dict_orig.json`: Original journal abbreviation dictionary
	- `journal_abbr_dict_new.json`: Updated journal abbreviation dictionary
	- `manuscript_orig.tex`: Original LaTeX manuscript
	- `manuscript_new.tex`: Formatted LaTeX manuscript
	- `reference.txt`: Reference list
	- `example.ipynb`: Sample notebook

## Usage
1. Install required Python packages
   ```bash
   pip install rapidfuzz numpy matplotlib
   ```
2. Refer to the sample notebook `examples/example.ipynb`
   - Load, update, and save journal abbreviation dictionary
   - Format and unify BibTeX file journal names
   - Link reference list and BibTeX entries
   - Replace \cite commands in LaTeX manuscript

## Main Class & Methods
- `TexCiteProcessor`
	- `load_journal_abbr_dict()`: Load abbreviation dictionary
	- `update_journal_abbr_dict()`: Update dictionary
	- `save_journal_abbr_dict()`: Save dictionary
	- `replace_journal_abbr_bib()`: Replace journal names in BibTeX file
	- `clear_confusing_chr_bib()`: Fix non-ASCII characters
	- `load_bibfile()`: Load BibTeX file
	- `load_reference()`: Load reference list
	- `link_reference_bibkey()`: Link references to BibTeX keys
	- `replace_cite_command_tex()`: Replace \cite commands in LaTeX manuscript
	- `histogtam_reference_scores()`: Visualize matching scores
	- `update_score_match_tol()`: Adjust matching threshold

## Sample Notebook
The workflow above can be executed in `examples/example.ipynb`.

## License
MIT License
