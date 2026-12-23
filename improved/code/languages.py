"""From the language names typed on the registration certificates to one name per language, spelled as the Stack Overflow
tag. The paper does not print its mapping: this one is ours. A name no rule catches keeps its own spelling, and so meets a
Stack Overflow tag only when the two are spelled alike."""
import re
RULES = [(r"JAVA ?SCRIPT|JAVA - JAVASCRIPT|JSCRIPT", "javascript"), (r"VB ?SCRIPT.*", "vbscript"), (r"ACTION ?SCRIPT.*|FLASH SCRIPT", "actionscript"),
    (r"(MS )?VBA.*|WORD BASIC|ACCESS (BASIC|VB)", "vba"), (r"VB ?\.? ?NET.*|VISUAL BASIC \.?NET.*", "vb.net"),
    (r"V ?ISUAL ?BA[SC][CI][CI].*|VUSUAL BASIC|MS VB.*|VB[ \-]?\d.*|VB|VB ENTERPRISE.*|VISUALBASIC.*", "vb6"),
    (r"ASP ?\.? ?NET.*", "asp.net"), (r"ASP|ASP \d.*|ASP / HTML|ACTIVE SERVER PAGES", "asp-classic"), (r"\.NET.*|DOT ?NET.*", ".net"),
    (r"C ?#.*|C SHARP", "c#"), (r"(MICROSOFT |BORLAND |TURBO )?C ?\+ ?\+.*|CPP|C\+\+ BUILDER.*|C BUILDER|BORLAND BUILDER C\+\+", "c++"),
    (r"VISUAL C ?\+\+.*|VISUAL C", "visual-c++"), (r"C|ANSI C|C \d.*|TURBO C.*|QUICK-C|HITECH C|MSC.*|C/C \+\+.*|C / .*", "c"),
    (r"OBJECT(IVE)?[ -]C", "objective-c"), (r"(BORLAND[ /])?(DELPHI|DELF)\b.*|DELPHI.*|OBJECT PASCAL", "delphi"),
    (r"(TURBO |T\. |I-|ISIS - )?PASCAL.*", "pascal"), (r"CLIPPER.*|CA ?- ?CLIPPER|CA CLIPPER|CLIPM.*|HARBOUR|XBASE", "clipper"),
    (r"J2EE|JAVA|JAVA[ /\-].*|ANDROID - JAVA", "java"), (r"P[YH]+T[HY]*ON.*", "python"), (r"PHP.*", "php"), (r"PERL.*", "perl"),
    (r"PL ?[/ \-]? ?SQL.*|ORACLE PL/SQL.*|PROCEDURES?", "plsql"), (r"(T-SQL|TRANSACT.*|SQL ?-? ?SERVER.*|MS-SQL|SQL \d.*)", "sql-server"),
    (r"ORACLE FORMS?.*|SQL[ -]FORMS.*|FORMS.*", "oracleforms"), (r"ORACLE.*|SGDB ORACLE", "oracle"), (r"MY ?SQL.*", "mysql"),
    (r"POSTGR.*", "postgresql"), (r"SQL|SQL-PLUS|SQLNET", "sql"), (r".*COBOL.*|CLBC.*|MICROFOCUS", "cobol"),
    (r"FORTRAN.*", "fortran"), (r"(MS[ -]?)?(ACCESS?S?|ACESS)( \d.*)?", "ms-access"), (r"(MS )?EXCELL?.*|EXECEL", "excel"),
    (r"(VISUAL )?FOX ?[ \-]?(PRO|BASE).*|VISUAL FOX.*|FOX|FOXPRO.*", "foxpro"), (r"D ?BASE.*|DB ?FAST", "dbase"),
    (r"P+OWE[RL] ?BUILDER.*|PB", "powerbuilder"), (r"ASSEMBL.*|ASM.*|MACRO ?ASSEMBLER|MACHINE CODE", "assembly"),
    (r"X?HTML.*", "html"), (r"DHTML|PHTML", "html"), (r"CSS.*", "css"), (r"XML", "xml"), (r"JSP", "jsp"), (r"JSF", "jsf"),
    (r"COLD ?FUSION|CFM", "coldfusion"), (r"MATLAB.*", "matlab"), (r"LAB ?VIEW.*", "labview"), (r"(A?UTO[ -]?)?LISP", "lisp"),
    (r"PROLOG.*", "prolog"), (r"(QUICK|TURBO|TRUE|Q|GW|BP)?[ -]?BASIC.*", "basic"), (r"LOTUS ?SCRIPT|LOTUSCRIPT", "lotusscript"),
    (r"LOTUS NOTES.*|NOTES", "lotus-notes"), (r"PROGRESS?.*|L4G PROGRESS|LG4 PROGRESS|4GL", "progress-4gl"), (r"ABAP.*", "abap"),
    (r"GENEXUS.*", "genexus"), (r"(MACROMEDIA |ADOBE |SHOCKWAVE )?FLASH.*", "flash"), (r"CRYSTAL REPORTS?.*", "crystal-reports"),
    (r"SHELL ?SCRIPT|SHELL|BASH", "bash"), (r"MS[ -]?DOS|DOS.*|SHELL - DOS", "batch-file"), (r"MUMPS|SUPER MUMPS", "mumps"), (r"CACHE.*|OPEN M", "intersystems-cache"),
    (r"NODE ?\.? ?JS.*", "node.js"), (r"R", "r"), (r"RUBY.*", "ruby"), (r"DJANGO", "django"), (r"SWIFT.*", "swift"), (r"KOTLIN.*", "kotlin"),
    (r"TYPE ?SCRIPT", "typescript"), (r"LUA|CGI LUA", "lua"), (r"TCL.*", "tcl"), (r"WINDOWS.*", "windows"), (r"DIRECTOR.*|LINGO", "adobe-director"),
    (r"MATHEMATICA.*", "wolfram-mathematica"), (r"INFORMIX.*", "informix"), (r"SYBASE|SYABASE", "sybase"), (r"VISUAL STUDIO.*", "visual-studio")]
RULES = [(re.compile(p), t) for p, t in RULES]
NOT_A_LANGUAGE = re.compile(r"-?N.O INFORMAD[OA]-?|OUTROS|PORTUGU.S|INFORMACAO INCORRETA|PROPRIA|BANCO (DE )?DADOS|PADRAO")

def language(name):
    """name: upper case, no accents, single spaces. Returns None for "not given" and the like."""
    if NOT_A_LANGUAGE.fullmatch(name): return None
    for p, t in RULES:
        if p.fullmatch(name): return t
    return name.lower().replace(" ", "-")
