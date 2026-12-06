from workbook.layout import COL, COMPANY_KEYS, DEFAULT_INTERVAL_REF, FLAG_YES, INTERVALS_REF, NEEDS_REDO, PROBLEMS


P1_LISTS = ("Blind 75", "Grind 75")
P2_LISTS = ("NeetCode 150",)


def priority(lists: str) -> int:

    '''
    Python mirror of the Priority formula.

    Parameters
    ----------
    lists : str
        The problem's Lists cell.

    Returns
    -------
    int
        1 for Blind 75 / Grind 75, 2 for NeetCode 150, 3 for the company extras.
    '''
   
    if any(name in lists for name in P1_LISTS):
        return 1
   
    if any(name in lists for name in P2_LISTS):
        return 2
   
    return 3


def _contains_any(names: tuple[str, ...], cell: str) -> str:
    
    '''
    Excel condition that is true when a cell contains any of the names.

    Parameters
    ----------
    names : tuple of str
        The texts to look for (case-insensitive).
   
     cell : str
        The cell reference.

    Returns
    -------
    str
        An ISNUMBER(SEARCH(...)) test, wrapped in OR(...) for several names.
    '''
    
    tests = [f'ISNUMBER(SEARCH("{name}",{cell}))' for name in names]
    condition = tests[0] if len(tests) == 1 else f"OR({','.join(tests)})"

    return condition


def _priority_formula(r: int) -> str:
   
    '''
    Priority: P1 for Blind 75 / Grind 75, P2 for NeetCode 150, P3 otherwise.

    Parameters
    ----------
    r : int
        The row number.

    Returns
    -------
    str
        The formula.
    '''
   
    lists = f"{COL['lists']}{r}"
    formula = f'=IF({_contains_any(P1_LISTS, lists)},"P1",IF({_contains_any(P2_LISTS, lists)},"P2","P3"))'
   
    return formula


def _next_review_formula(r: int) -> str:
    
    '''
    Next Review: latest of (Date Solved, Last Reviewed) + base interval of the confidence x (1 + Reviews).

    Parameters
    ----------
    r : int
        The row number.

    Returns
    -------
    str
        The formula (empty until the problem is solved).
    '''

    solved, last, confidence, reviews = (f"{COL[key]}{r}" for key in ("date_solved", "last_reviewed", "confidence", "reviews"))
    
    latest = f"MAX({solved},{last})"
    interval = f"IFERROR(VLOOKUP({confidence},{INTERVALS_REF},2,FALSE),{DEFAULT_INTERVAL_REF})"
    multiplier = f"(1+N({reviews}))"
    formula = f'=IF({solved}="","",{latest}+{interval}*{multiplier})'

    return formula


def _due_formula(r: int) -> str:

    '''
    Review Due: DUE when flagged, marked Needs Redo or past the Next Review date.

    Parameters
    ----------
    r : int
        The row number.

    Returns
    -------
    str
        The formula.
    '''

    flag, status, nxt = (f"{COL[key]}{r}" for key in ("flag", "status", "next_review"))

    is_flagged = f'{flag}="{FLAG_YES}"'
    needs_redo = f'{status}="{NEEDS_REDO}"'
    is_overdue = f"AND(ISNUMBER({nxt}),{nxt}<=TODAY())"
    formula = f'=IF(OR({is_flagged},{needs_redo},{is_overdue}),"DUE","")'

    return formula


def problem_formulas(r: int) -> dict[str, str]:
    
    '''
    Formulas of the computed columns of a Problems row.

    Parameters
    ----------
    r : int
        The row number.

    Returns
    -------
    dict
        {column key: formula} for priority, companies, next_review and due.
    '''

    formulas = {
                    "priority": _priority_formula(r),
                    "companies": f"=COUNT({COL[COMPANY_KEYS[0]]}{r}:{COL[COMPANY_KEYS[-1]]}{r})",
                    "next_review": _next_review_formula(r),
                    "due": _due_formula(r),
                }
   
    return formulas


def log_title_formula(r: int) -> str:

    '''
    Review Log title: looked up from the Problems sheet by ID.

    Parameters
    ----------
    r : int
        The Review Log row number.

    Returns
    -------
    str
        The formula.
    '''
    
    formula = f'=IFERROR(INDEX({PROBLEMS}!$B:$B,MATCH(B{r},{PROBLEMS}!$A:$A,0)),"")'

    return formula