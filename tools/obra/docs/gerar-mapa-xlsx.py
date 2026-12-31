#!/usr/bin/env python3
"""Mapa de quantidades em Excel, a partir do JSON escrito por gerar-mapa.js. Uma folha de resumo e uma por capítulo,
colunas de preço unitário e total com fórmulas, sem valores. Aileron não existe no Excel: usa-se Arial, cores do design system."""
import json, sys, os
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
J = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'trabalho/documentos/PoliLiving-mapa-de-quantidades.json')
X = J.replace('.json', '.xlsx')
d = json.load(open(J, encoding='utf-8'))
O = d.get('obra', {'blocos': 1, 'terreno': None, 'especialidades': False})
NB = O['blocos']; MULTI = NB > 1; ESP = O.get('especialidades')
COLS = ['Art.', 'Designação', 'Un.', 'Por bloco' if MULTI else 'Quantidade'] + ([f'{NB} blocos'] if MULTI else []) + ['Preço unitário (€)', f'Total {NB} blocos (€)' if MULTI else 'Total (€)']
LARG = [9, 72, 7, 13] + ([13] if MULTI else []) + [18, 18]
QC = 5 if MULTI else 4          # coluna da quantidade que multiplica o preço
PC, TC = QC + 1, QC + 2        # preço unitário, total
TL = get_column_letter(TC)
INK, MUTED, ORANGE, LINE = '141414', '6A6866', 'CD500E', 'D8D5CF'
f_norm = Font(name='Arial', size=10, color=INK); f_mut = Font(name='Arial', size=9, color=MUTED); f_b = Font(name='Arial', size=10, bold=True, color=INK)
f_h1 = Font(name='Arial', size=16, bold=True, color=INK); f_h2 = Font(name='Arial', size=12, bold=True, color=INK); f_or = Font(name='Arial', size=9, bold=True, color=ORANGE)
fill = PatternFill('solid', fgColor='F1EFEB'); thin = Side(style='thin', color=LINE); ink = Side(style='thin', color=INK)
b_bot = Border(bottom=thin); b_ink = Border(bottom=ink); b_top = Border(top=ink)
wrap = Alignment(wrap_text=True, vertical='top'); right = Alignment(horizontal='right', vertical='top'); top = Alignment(vertical='top')
wb = Workbook(); ws = wb.active; ws.title = 'Resumo'
def cab(ws, titulo, sub):
    ws['A1'] = 'POLILIVING'; ws['A1'].font = f_or
    ws['A2'] = titulo; ws['A2'].font = f_h1
    ws['A3'] = sub; ws['A3'].font = f_mut
    ws.sheet_view.showGridLines = False
    ws.merge_cells('A3:F3'); ws['A3'].alignment = Alignment(wrap_text=True, vertical='top'); ws.row_dimensions[3].height = 30
    ws.page_setup.orientation = 'portrait'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_options.horizontalCentered = True; ws.page_margins.left = ws.page_margins.right = 0.5
titulo = ('Mapa de quantidades das especialidades' if ESP else 'Mapa de quantidades') + (f": {O['terreno']}" if O.get('terreno') else ' de um edifício')
sub = (f"{NB} blocos iguais de dezasseis habitações ({O['casas']} casas: {O['T1']} T1 e {O['T2']} T2), {d['edificio']['Ap']:.1f} m² de área útil por bloco. " if MULTI else f"Dezasseis habitações ({d['edificio']['T1']} T1 e {d['edificio']['T2']} T2), {d['edificio']['Ap']:.1f} m² de área útil. ") + ('Capítulos 11 a 16, as especialidades. ' if ESP else '') + f"Preços sem IVA, a preencher pelo concorrente. {d['data']}."
cab(ws, titulo, sub)
ws['A5'] = 'Cap.'; ws['B5'] = 'Designação'; ws['C5'] = 'Artigos'; ws['D5'] = 'Total (€)'
for c in 'ABCD': ws[f'{c}5'].font = f_mut; ws[f'{c}5'].border = b_ink
r = 6
nomes = []
for cap in d['capitulos']:
    nome = f"{cap['n']} {cap['nome']}"[:31].replace('/', '-'); nomes.append(nome)
    ws.cell(r, 1, cap['n']).font = f_norm; ws.cell(r, 2, cap['nome']).font = f_norm; ws.cell(r, 3, len(cap['itens'])).font = f_norm
    ws.cell(r, 4, f"='{nome}'!{TL}{len(cap['itens']) + 7}").number_format = '#,##0.00 €'; ws.cell(r, 4).font = f_norm
    for c in range(1, 5): ws.cell(r, c).border = b_bot; ws.cell(r, c).alignment = top
    r += 1
ws.cell(r, 2, (f'Total dos {NB} blocos, sem IVA' if MULTI else 'Total do edifício, sem IVA') + (' (especialidades)' if ESP else '')).font = f_b; ws.cell(r, 4, f'=SUM(D6:D{r - 1})').font = f_b; ws.cell(r, 4).number_format = '#,##0.00 €'
for c in range(1, 5): ws.cell(r, c).border = b_top
ws.cell(r + 1, 2, 'IVA à taxa em vigor (a indicar)').font = f_mut; ws.cell(r + 1, 4, f'=D{r}*0.23').number_format = '#,##0.00 €'; ws.cell(r + 1, 4).font = f_mut
ws.cell(r + 2, 2, 'Total com IVA').font = f_b; ws.cell(r + 2, 4, f'=D{r}+D{r + 1}').number_format = '#,##0.00 €'; ws.cell(r + 2, 4).font = f_b
ws.cell(r + 4, 1, 'Condições: fundações superficiais até 0,70 m; infraestruturas à porta do lote; sem ramais, taxas, licenças, arruamentos, passeio nem estacionamento. ' + ('Os artigos marcados como alternativa (variante B) não somam ao total. ' if O.get('fachada', 'A') == 'A' else 'Fachadas em betão pré-fabricado de 0,20 m com isolamento pelo interior. ') + (f'Os {NB} blocos são iguais: quantidade por bloco e para os {NB} blocos; o total calcula-se para os {NB} blocos. ' if MULTI else '') + 'vg: valor global.').font = f_mut
ws.merge_cells(start_row=r + 4, start_column=1, end_row=r + 4, end_column=4)
ws.unmerge_cells('A3:F3'); ws.merge_cells('A3:D3'); ws.cell(r + 4, 1).alignment = wrap; ws.row_dimensions[r + 4].height = 48
for c, w in zip('ABCD', (8, 70, 10, 18)): ws.column_dimensions[c].width = w
for cap, nome in zip(d['capitulos'], nomes):
    s = wb.create_sheet(nome); cab(s, f"{cap['n']} {cap['nome']}", 'Quantidades medidas sobre a geometria do projeto. Preço unitário a preencher; o total calcula-se.')
    for i, (t, w) in enumerate(zip(COLS, LARG), 1):
        c = s.cell(5, i, t); c.font = f_mut; c.border = b_ink; s.column_dimensions[get_column_letter(i)].width = w
        if i >= 4: c.alignment = right
    r = 6
    for it in cap['itens']:
        alt = it.get('alternativa')
        s.cell(r, 1, it['n']); s.cell(r, 2, it['desc'] + (' [alternativa, não soma]' if alt else '')); s.cell(r, 3, it['um']); s.cell(r, 4, it['q'])
        if MULTI: s.cell(r, 5, f'=D{r}*{NB}').number_format = '0.##'
        s.cell(r, PC).number_format = '#,##0.00 €'; s.cell(r, PC).fill = fill
        qL, pL = get_column_letter(QC), get_column_letter(PC)
        s.cell(r, TC, f'=IF({pL}{r}="","",{qL}{r}*{pL}{r})' if not alt else '').number_format = '#,##0.00 €'
        for c in range(1, TC + 1):
            cell = s.cell(r, c); cell.font = f_mut if alt else f_norm; cell.border = b_bot; cell.alignment = wrap if c == 2 else (right if c >= 4 else top)
        s.cell(r, 4).number_format = '0.##' if isinstance(it['q'], float) else '0'
        s.row_dimensions[r].height = max(15, 13 * (1 + len(it['desc']) // 85))
        r += 1
    s.cell(r + 1, 2, f"Total do capítulo {cap['n']}").font = f_b
    s.cell(r + 1, TC, f'=SUM({TL}6:{TL}{r - 1})').font = f_b; s.cell(r + 1, TC).number_format = '#,##0.00 €'
    for c in range(1, TC + 1): s.cell(r + 1, c).border = b_top
    s.freeze_panes = 'A6'
    # o resumo aponta para a linha do total: itens + 7
    assert r + 1 == len(cap['itens']) + 7
wb.save(X); print(X, len(nomes), 'folhas')
