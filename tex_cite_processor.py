import json
import os
from rapidfuzz import fuzz
import numpy as np
import re
import datetime
import matplotlib.pyplot as plt


class TexCiteProcessor:

    ERROR_EMPTY_ABBR_JNL_DICT = \
        "self.jnl_abbr_rpl_dict is empty. Load a journal abbreviation dictionary first using self.load_journal_abbr_dict()"
    ERROR_EMPTY_BIB_ENTRIES = \
        "self.bib_entries is empty. Load a BibTeX file first using self.load_bibfile()"
    ERROR_EMPTY_REFERENCES = \
        "self.references is empty. Load a reference file first using self.load_reference()"
    ERROR_EMPTY_TEX = \
        "self.tex_contents is empty. Load a LaTeX file first using self.load_tex()"
    ERROR_EMPTY_REFKEY_CMD_DICT = \
        "self.refkey_cmd_dict is empty. Run self.replace_cite_command() first."


    def __init__(self) -> None:
        self.jnl_abbr_rpl_dict = {}
        self.references = {}  # Dictionary to hold references with their titles
        self.bib_entries = {}
        self._score_match_tol = 80  # Threshold for matching titles to references
        self.tex_contents = ""
        self.refkey_cmd_dict = {}  # Dictionary to hold citation commands

        pass
        return

    def _check_abbr_registered(self, journals: list[str]) -> bool:
        # if not self.jnl_abbr_rpl_dict:
        #     raise ValueError(self.ERROR_EMPTY_ABBR_JNL_DICT)
        
        abbr_not_found = False
        journal_name_not_found = []
        for journal_name in journals:
            if journal_name and (journal_name not in self.jnl_abbr_rpl_dict):
                # print(f"Journal abbreviation for '{journal_name}' not registered in self.jnl_abbr_rpl_dict. Add it by self.update_journal_abbr_dict().")
                abbr_not_found = True
                journal_name_not_found.append(journal_name)
        journal_name_not_found = list(set(journal_name_not_found))  # Remove duplicates

        ### Print the journal names not found in the abbreviation dictionary
        if abbr_not_found:
            print(f"Journal abbreviation not found for {len(journal_name_not_found)} jounrals.")
            print(f"update self.jnl_abbr_rpl_dict by self.update_journal_abbr_dict()")
            print(f"or, add the following contetns to json file:")
            """
            json style like this:
            {
                "AIAA J.": "AIAA J.",
                "AIAA Journal": "AIAA J.",
                "AIP Adv.": "AIP Adv.",
                "ASME 2010 Dynamic Systems and Control Conference": "ASME 2010 Dynamic Systems and Control Conference",
                "Acta Mech. Sin.": "Acta Mech. Sin.",
            }
            """
            # print(json.dumps(journal_name_not_found, ensure_ascii=False, indent=2))
            print("{")
            for i_jn, jn in enumerate(journal_name_not_found):
                if i_jn != len(journal_name_not_found) - 1:
                    print(f"    \"{jn}\": \"{jn}\",")
                else:
                    print(f"    \"{jn}\": \"{jn}\"")
            print("}")
        
        return abbr_not_found

    def _check_abbr_registered_bibentries(self, bibentries: dict) -> bool:
        journals = []
        for entry in bibentries.values():
            journal_name = entry.get('journal', None)
            if journal_name:
                journals.append(journal_name)
        journals_unique = list(set(journals))  # Remove duplicates
        abbr_not_found = self._check_abbr_registered(journals_unique)
        return abbr_not_found

    def _extract_journal_from_bib(self, bibpath: str) -> list[str]:
        """
        Extracts journal names from a .bib file.

        Args:
            bibpath (str): Path to the .bib file.

        Returns:
            list[str]: List of journal names without duplicates.
        """
        journals = []
        with open(bibpath, encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line.startswith('journal'):
                    parts = line.split('=', 1)
                    if len(parts) == 2:
                        value = parts[1].strip().split('"')[1]
                        journals.append(value)
        
        journals = list(set(journals))  # Remove duplicates
        journals.sort()
        return journals
    
    def check_abbr_registered_bibpath(self, bibpath: str, varbose: bool = True) -> bool:
        journals_unique = self._extract_journal_from_bib(bibpath)
        abbr_not_found = self._check_abbr_registered(journals_unique)
        
        if abbr_not_found:
            msg = f"Journal abbreviation not found for some entries. Please update self.jnl_abbr_rpl_dict and try again."
        else:
            msg = "All journal abbreviations are registered."
        if varbose:
            print(msg)
        return abbr_not_found

    def _sort_jnl_abbr_rpl_dict(self) -> None:
        self.jnl_abbr_rpl_dict = dict(sorted(self.jnl_abbr_rpl_dict.items()))
        return
    
    def update_journal_abbr_dict(self, journal_abbrs: dict, sort: bool = False) -> None:
        self.jnl_abbr_rpl_dict.update(journal_abbrs)
        if sort:
            self._sort_jnl_abbr_rpl_dict()
        return
    
    def save_journal_abbr_dict(self, jsonpath: str, sort: bool = False) -> None:
        """
        Saves the journal abbreviation replacement dictionary to a JSON file.
        Args:
            jsonpath (str): Path to the JSON file where the dictionary will be saved.
        Note:
            The '.json' extension will be added automatically if not present.
        """
        if not jsonpath.lower().endswith('.json'):
            jsonpath += '.json'

        folder = os.path.dirname(jsonpath)
        if folder and not os.path.exists(folder):
            os.makedirs(folder, exist_ok=True)

        if sort:
            self.jnl_abbr_rpl_dict = dict(sorted(self.jnl_abbr_rpl_dict.items()))

        with open(jsonpath, 'w', encoding='utf-8') as f:
            json.dump(self.jnl_abbr_rpl_dict, f, ensure_ascii=False, indent=2)
        print(f"self.jnl_abbr_rpl_dict saved to {jsonpath}")
        return

    def load_journal_abbr_dict(self, jsonpath: str, sort: bool = False) -> dict:
        """
        Loads a dictionary of journal abbreviations from a JSON file.

        Args:
            jsonpath (str): Path to the JSON file containing journal abbreviations.
                            If the provided path does not end with '.json', the extension is appended automatically.

        Side Effects:
            Sets the instance variable `self.jnl_abbr_rpl_dict` with the loaded dictionary.

        Prints:
            Confirmation message indicating the source file and the target variable.

        Returns:
            None
        """
        if not jsonpath.lower().endswith('.json'):
            jsonpath += '.json'
        with open(jsonpath, 'r', encoding='utf-8') as f:
            self.jnl_abbr_rpl_dict = json.load(f)
        if sort:
            self._sort_jnl_abbr_rpl_dict()
        print(f"loaded from {jsonpath} -> self.jnl_abbr_rpl_dict")
        return self.jnl_abbr_rpl_dict
    
    def clear_confusing_chr_bib(self, 
                                bibpath_orig: str, 
                                bibpath_dist: str|None = None, 
                                dryrun: bool = False
                                ) -> list[list[str]]:
        """
        Processes a BibTeX file to replace confusing dash characters.
        This function reads a BibTeX file from `bibpath_orig`, replaces en-dash (–, U+2013), figure dash (‒, U+2010),
        and em-dash (—, U+2014) characters in each line. In the `pages` field, these dashes are replaced with double hyphens (`--`),
        while in other fields (e.g., title), they are replaced with a single hyphen (`-`). The processed lines are written to
        `bibpath_dist`. 
        Args:
            bibpath_orig (str): Path to the original BibTeX file to process.
            bibpath_dist (str): Path to write the processed BibTeX file.
        Returns:
            list[list[str]]: A list of lists, where each inner list contains a non-ASCII character and the line in which it was found.
        """

        if dryrun:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            bibpath_dist = f"dryrun_{timestamp}.bib"
        else:
            if not bibpath_dist:
                raise ValueError("bibpath_dist must be specified unless dryrun is True.")
            if os.path.abspath(bibpath_orig) == os.path.abspath(bibpath_dist):
                folder = os.path.dirname(bibpath_orig)
                timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                bibpath_dist = os.path.join(folder, f"tmp_{timestamp}.bib")
                replace_after = True
            else:
                replace_after = False

        two_bite_arr = []
        should_be_replaced = []
        with open(bibpath_orig, encoding='utf-8') as fin, open(bibpath_dist, 'w', encoding='utf-8') as fout:
            for line in fin:
                orig_line = line
                if ("\u2010" in line) or ("\u2013" in line) or ("\u2014" in line):
                    # Replace en-dash (–, U+2013) in pages field with --
                    if re.match(r'\s*pages\s*=\s*"[0-9A-Za-z]*[\u2010\u2013\u2014][0-9A-Za-z]*"', line):
                        line = line \
                            .replace('\u2010', '--') \
                            .replace('\u2013', '--') \
                            .replace('\u2014', '--')
                            
                    # Replace en-dash in other fields (e.g., title) with -
                    else:
                        line = line \
                            .replace('\u2010', '-') \
                            .replace('\u2013', '-') \
                            .replace('\u2014', '-')
                    print(f"Replaced en-dash: {orig_line.strip()} -> {line.strip()}")
                    if dryrun:
                        should_be_replaced.append([char for char in ['\u2010', '\u2013', '\u2014'] if char in orig_line])
                    
                # # Check for other 2-byte (non-ASCII) characters
                # for char in line:
                #     if ord(char) > 127 and char != '–':
                #         two_bite_arr.append([char, orig_line])
                #         print(f"Warning: Found non-ASCII character '{char}' in line: {orig_line.strip()}")
                if not dryrun:
                    fout.write(line)
            # ### end for line in fin:
        if dryrun:
            os.remove(bibpath_dist)
            return list(set(should_be_replaced))
        else:
            if replace_after:
                os.remove(bibpath_orig)
                os.rename(bibpath_dist, bibpath_orig)
            return two_bite_arr

    def replace_journal_abbr_bib(self, bibpath_orig: str, bibpath_dist: str, clear_non_ancii: bool = True) -> str:
        """
        Replaces journal names in a .bib file with their abbreviations and saves to a new file.
        First, it checks if all journal names are registered in self.jnl_abbr_rpl_dict.

        Args:
            bibpath_orig (str): Path to the original .bib file.
            bibpath_dist (str): Path to the destination .bib file.
        """
        if not self.jnl_abbr_rpl_dict:
            raise ValueError(self.ERROR_EMPTY_ABBR_JNL_DICT)
        
        abbr_not_found = self.check_abbr_registered_bibpath(bibpath_orig, varbose=False)
        if abbr_not_found:
            msg = f"Journal abbreviation not found for some entries. Please update self.jnl_abbr_rpl_dict and try again."
            print(msg)
            return msg
        else:

            with open(bibpath_orig, encoding='utf-8') as fin, open(bibpath_dist, 'w', encoding='utf-8') as fout:
                for line in fin:
                    if line.strip().startswith('journal'):
                        ### rewrite this line
                        parts = line.split('=', 1)
                        if len(parts) == 2:
                            after_equal = parts[1]
                            # Extract journal name between quotes
                            if '"' in after_equal:
                                journal_name = after_equal.split('"')[1]
                                abbr = self.jnl_abbr_rpl_dict.get(journal_name, None)
                                if abbr is None:
                                    raise ValueError(f"Journal abbreviation for '{journal_name}' not registered in self.jnl_abbr_rpl_dict. add it by self.update_journal_abbr_dict()")
                                # Replace journal name with abbreviation
                                new_value = after_equal.replace(journal_name, abbr)
                                line = parts[0] + '=' + new_value
                            else:
                                raise ValueError(f"Expected journal name to be enclosed in quotes in line: {line}")
                        else:
                            raise ValueError(f"'=' assumed to be appear only once in line: {line}")
                    fout.write(line)
                # ### end for line in fin:
            # ### end with open

            if clear_non_ancii:
                _ = self.clear_confusing_chr_bib(bibpath_dist, bibpath_dist)
                # if len(two_bite_arr) > 0:
                #     print("[Warning] Found non-ASCII characters (not replaced) in the .bib file:")
                    # for char, line in two_bite_arr:
                    #     print(f"  Character: '{char}' found in line: {line.strip()}")
                    # print("These characters were not replaced, but you may want to check them.")
            
            print(f"Journal names replaced and saved to {bibpath_dist}")
            return bibpath_dist
        # ### end if abbr_not_found:

    def _bibfile2dict(self, bibpath: str) -> dict:
        """
        Parses a BibTeX file and loads its entries into a dictionary.
        Args:
            bibpath (str): The path to the BibTeX (.bib) file to be loaded.
        Returns:
            dict: A dictionary of BibTeX entries, where each key is the citation key and the value is a dictionary
                  containing the entry type, key, and associated fields.
        Notes:
            - Handles multi-line values for fields such as title, author, and abstract.
            - If parsing of entry type, key, or key-value pairs fails, a warning is printed and the raw line is stored.
            - Entries are stored in bib_entries.
        """
        bib_entries = {}
        entry = {}
        key = None
        inside_entry = False
        with open(bibpath, encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line.startswith('@'):
                    entry = {}
                    inside_entry = True
                    # Extract entry type and key
                    try:
                        entry_type, rest = line[1:].split('{', 1)
                        key = rest.split(',', 1)[0].strip()
                        entry['entry_type'] = entry_type.strip()
                        entry['key'] = key
                    except Exception:
                        entry['entry_type'] = None
                        entry['key'] = None
                        key = None
                        print(f"Warning: Failed to parse entry type or key in line: {line}")
                elif inside_entry and '=' in line:
                    try:
                        k, v = line.split('=', 1)
                        k = k.strip()
                        v = v.strip().rstrip(',')
                        # Remove quotes if present
                        if v.startswith('"'):
                            v = v[1:]
                        if v.endswith('"'):
                            v = v[:-1]
                        entry[k] = v
                    except Exception:
                        entry['raw_' + str(len(entry))] = line
                        print(f"Warning: Failed to parse key-value pair in line: {line}")
                elif inside_entry and line == '}':
                    if entry and key:
                        bib_entries[key] = entry
                    entry = {}
                    key = None
                    inside_entry = False
                elif inside_entry and line:
                    # Handle multi-line values (e.g., title, author, abstract)
                    if entry:
                        last_key = list(entry.keys())[-1] if entry else None
                        if last_key and not last_key.startswith('raw_'):
                            v = line.strip().rstrip(',')
                            if v.startswith('"'):
                                v = v[1:]
                            if v.endswith('"'):
                                v = v[:-1]
                            entry[last_key] += ' ' + v
                        else:
                            entry['raw_' + str(len(entry))] = line
        if entry and key:
            bib_entries[key] = entry
        return bib_entries

    def load_bibfile(self, bibpath: str) -> dict:
        """
        Loads a BibTeX file and parses its entries into a dictionary.
        Args:

            bibpath (str): The path to the BibTeX (.bib) file to be loaded.
        Returns:
            dict: A dictionary of BibTeX entries, where each key is the citation key and the value is a dictionary
                  containing the entry type, key, and associated fields.
        Notes:
            - Handles multi-line values for fields such as title, author, and abstract.
            - If parsing of entry type, key, or key-value pairs fails, a warning is printed and the raw line is stored.     
            - Entries are stored in self.bib_entries.
        """
        if not os.path.exists(bibpath):
            raise FileNotFoundError(f"BibTeX file not found: {bibpath}")
        self.bib_entries = self._bibfile2dict(bibpath)

        _ = self.detect_warning_bib(bibpath)

        print(f"BibTeX file loaded and parsed: {bibpath}")
        return self.bib_entries
    
    def _find_not_allowed_fields(self, bib_entries: dict) -> list[str]:

        field_added_in_class = [
            "entry_type",
            "key",
        ]
        allowed_fields_article_bibtex = [
            "author",
            "title",
            "journal",
            "year",
            "volume",
            "number",
            "pages",
            "month",
            "note",
            "publisher",
        ]
        allowed_fields_article_bibtex.extend(field_added_in_class)
        not_allowed_fields = []
        for _, entry in bib_entries.items():
            if entry.get('entry_type', None).lower() == 'article':
                for field in entry.keys():
                    if field not in allowed_fields_article_bibtex:
                        if field not in not_allowed_fields:
                            not_allowed_fields.append(field)

        return not_allowed_fields

    def detect_warning_bib(self, bibpath: str) -> list[str]:

        if not os.path.exists(bibpath):
            raise FileNotFoundError(f"BibTeX file not found: {bibpath}")
        bib_entries = self._bibfile2dict(bibpath)
        errmsg = []
        
        not_allowed_fields = self._find_not_allowed_fields(bib_entries)
        if not_allowed_fields:
            msg = f"Warning: The following fields may raise errors in BibTeX: {not_allowed_fields}"
            errmsg.append(msg)
            print(msg)
        
        should_be_replaced = self.clear_confusing_chr_bib(bibpath, None, dryrun=True)
        if len(should_be_replaced) > 0:
            msg = f"Warning: The following characters  may raise errors in BibTeX: {should_be_replaced}"
            errmsg.append(msg)
            print(msg)

        return errmsg


    def load_reference(self, referencepath: str, citationstyle: str = "APS") -> list[dict]:
        """
        """
        if citationstyle in ["APS", "IEEE"]:
            with open(referencepath, encoding='utf-8') as f:
                for line in f:
                    if line.startswith('['):
                        refkey = str(int(line.split('[')[1].split(']')[0].strip()))  # Extract the refkey in brackets
                        self.references[refkey] = {
                            "reftxt": line.split(']')[1]
                            }
            return self.references
        else:
            raise ValueError(f"Unsupported citation style: {citationstyle}.")
    
    def _clear_bibkey(self) -> None:
        for refkey in self.references.keys():
            self.references[refkey]["bibkey"] = None
        return

    def _check_not_found_bibkey(self) -> list[str]:
        not_found = []
        for refkey, ref in self.references.items():
            if ("bibkey" not in ref):
                print(f"Reference [{refkey}] does not have a bibkey entry.")
                not_found.append(refkey)
            elif ref["bibkey"] is None:
                print(f"Reference [{refkey}] has a bibkey entry but it is None.")
                not_found.append(refkey)
        return not_found
    
    def _check_duplicated_bibkey(self) -> list[str]:
        bibkey_to_refkey = {}
        duplicated = []
        for refkey, ref in self.references.items():
            bibkey = ref.get("bibkey")
            if bibkey is not None:
                if bibkey in bibkey_to_refkey:
                    print(f"bibkey '{bibkey}' is duplicated between reference [{bibkey_to_refkey[bibkey]}] and [{refkey}]")
                    duplicated.append(refkey)
                    duplicated.append(bibkey_to_refkey[bibkey])
                else:
                    bibkey_to_refkey[bibkey] = refkey
        # Remove duplicates in the output list
        duplicated = list(set(duplicated))
        return duplicated

    def link_reference_bibkey(self, clearbibkey: bool = False) -> None:
        """
        Links references to BibTeX entry keys based on fuzzy matching of reference text and BibTeX titles.
        This method attempts to associate each reference in `self.references` with the most similar BibTeX entry in
        `self.bib_entries` using fuzzy string matching. The matching score is computed for each reference-title pair,
        and the BibTeX key with the highest score above a specified tolerance (`self._score_match_tol`) is assigned.
        If no suitable match is found, the reference's `bibkey` is set to None and an error message is printed.
        Optionally, existing bibkey assignments can be cleared before processing.
        Args:
            clearbibkey (bool, optional): If True, clears all existing bibkey assignments before linking. Defaults to False.
        Raises:
            ValueError: If `self.bib_entries` or `self.references` are empty.
        Side Effects:
            - Updates `self.references` with matched `bibkey` and matching `score`.
            - Prints error messages if references cannot be matched or if there are issues with bibkey assignments.
        Returns:
            None
        """

        ill = False
        if not self.bib_entries:
            raise ValueError(self.ERROR_EMPTY_BIB_ENTRIES)
        if not self.references:
            raise ValueError(self.ERROR_EMPTY_REFERENCES)
        
        if clearbibkey:
            self._clear_bibkey()

        for refkey in self.references.keys():
            reftxt = self.references[refkey]['reftxt']
            scores = np.zeros(len(self.bib_entries))
            entry_keys = list(self.bib_entries.keys())
            for i_entry, key in enumerate(entry_keys):
                title = self.bib_entries[key].get('title', '')
                if title:
                    reftxt_rev = reftxt.lower() \
                        .replace("\\textit{", "") \
                        .replace("{", "") \
                        .replace("}", "") 
                    title_rev = title.lower() \
                        .replace("\\textit{", "") \
                        .replace("{", "") \
                        .replace("}", "")
                    scores[i_entry] = fuzz.partial_ratio(reftxt_rev, title_rev)
            if np.max(scores) < self._score_match_tol:
                print(f"Reference [{refkey}] does not match any BibTeX entry with sufficient score. Scores: {max(scores):.1f}")
                print(f"maybe you should add this reference to the BibTeX file.")
                print(f"  ref: {reftxt}")
                self.references[refkey]["bibkey"] = None
                ill = True
            self.references[refkey]["bibkey"] = entry_keys[np.argmax(scores)]
            self.references[refkey]["score"] = float(np.max(scores))
        # ### end for refkey in self.references.keys():
        if ill:
            print("[Error] some references are not linked to bibkeys correctly. Please check the output above.")
            return

        out = self._check_not_found_bibkey()
        if len(out) > 0:
            ill = True
        out = self._check_duplicated_bibkey()
        if len(out) > 0:
            ill = True
        if not ill:
            print("All references are linked to bibkeys correctly.")
        else:
            print("[Error] some references are not linked to bibkeys correctly. Please check the output above.")
        
        return

    def histogtam_reference_scores(self) -> None:

        scores = [ref.get('score', 0) for ref in self.references.values()]
        plt.hist(scores, bins=50, range=(0, 100), edgecolor='black', alpha=0.7)
        plt.xlabel('Score')
        plt.ylabel('Frequency')
        plt.xlim(0, 100)
        plt.title('Histogram of Reference Scores')
        plt.show()
        print("Based on this figure, update score_match_tol by self.update_score_match_tol(new_tol)")

        return

    def update_score_match_tol(self, new_tol: int) -> int:
        """
        Updates the threshold for matching reference titles to BibTeX entries.

        Args:
            new_tol (int): New threshold value (0-100).
        """
        if not (0 <= new_tol <= 100):
            raise ValueError("new_tol must be between 0 and 100.")
        self._score_match_tol = new_tol
        print(f"Score match tolerance updated to {new_tol}")
        return
    
    def load_tex(self, texpath: str) -> str:
        with open(texpath, encoding='utf-8') as f:
            self.tex_contents = f.read()
        return self.tex_contents

    def make_cite_command(self, citationstyle: str = "APS", cleardict: bool = True) -> dict|None:
        """
        Replaces citation commands in a LaTeX file with the appropriate BibTeX keys.
        Args:
            texpath (str): Path to the original LaTeX file.
            texpath_dist (str): Path to the destination LaTeX file.
        """
        if cleardict:
            self.refkey_cmd_dict = {}

        if citationstyle in ["APS", "IEEE"]:

            # Pattern to match [str] where str contains numbers, "-", "–", or ","
            # in tex file, you can find them by ctrl+F-> "\[[0-9]"
            pattern = r"(\[[0-9,\-\–]+\])"
            matches = re.findall(pattern, self.tex_contents)
            for match in matches:
                if match not in self.refkey_cmd_dict:
                    match_uni = match \
                        .replace("[", "") \
                        .replace("]", "") \
                        .replace("–", "-") \
                        .replace("--", "-") \
                        .replace(" ", "")
                    expanded = []
                    for part in match_uni.split(','):
                        part = part.strip()
                        if '-' in part:
                            start, end = part.split('-')
                            expanded.extend(str(i) for i in range(int(start), int(end) + 1))
                        else:
                            expanded.append(part)
                    expanded_str = ','.join(expanded)
                    self.refkey_cmd_dict[match] = {}
                    self.refkey_cmd_dict[match]["cite_expnded"] = expanded_str
            
            for match in self.refkey_cmd_dict.keys():
                expanded_str = self.refkey_cmd_dict[match]["cite_expnded"]
                """
                for each key in expanded_str (separeted by ',')
                find the bibkey in self.references
                and make citation command like
                "\cite{epr,feyn54,Bire82,Berman1983,witten2001,Davies1998}"
                and
                insert into
                self.refkey_cmd_dict[match]["command"]
                """
                bibkeys = []
                ill = False
                for refnum in expanded_str.split(','):
                    refnum = refnum.strip()
                    bibkey = self.references.get(refnum, {}).get("bibkey")
                    if bibkey:
                        bibkeys.append(bibkey)
                    else:
                        print(f"Warning: BibTeX key for reference [{refnum}] not found. Skipping.")
                        ill = True
                command = f"\\cite{{{','.join(bibkeys)}}}"
                self.refkey_cmd_dict[match]["command"] = command
            
            if ill:
                print("[Error] some references are not linked to bibkeys correctly. Please check the output above.")
                return None


            # print("result:")
            # print(self.refkey_cmd_dict)
            return self.refkey_cmd_dict

    def write_replaced_cite_command_in_tex(self, texpath_dist: str) -> str:
        if not self.tex_contents:
            raise ValueError(self.ERROR_EMPTY_TEX)
        if not self.refkey_cmd_dict:
            raise ValueError(self.ERROR_EMPTY_REFKEY_CMD_DICT)

        for match, cmd_info in self.refkey_cmd_dict.items():
            command = cmd_info["command"]
            self.tex_contents = self.tex_contents.replace(match, command)
        
        with open(texpath_dist, 'w', encoding='utf-8') as f:
            f.write(self.tex_contents)
        print(f"Replaced citation commands in LaTeX file and saved to {texpath_dist}")
        return texpath_dist

    def replace_cite_command_tex(self, 
                            texpath_orig: str, 
                            texpath_dist: str,
                            citationstyle: str = "APS") -> dict|None:
        self.load_tex(texpath_orig)
        res = self.make_cite_command(citationstyle=citationstyle, cleardict=True)
        if res is None:
            return 0
        else:
            self.write_replaced_cite_command_in_tex(texpath_dist)
            return 1
        