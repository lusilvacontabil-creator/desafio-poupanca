// Exporta o desafio dos quadradinhos para Excel (.xlsx) e PDF, sem bibliotecas
// externas, e monta o texto de resumo para compartilhar.
//
// Uso: Exportar.xlsx(dados), Exportar.pdf(dados) -> Uint8Array; Exportar.texto(dados) -> string
// dados = { nome, ano, valor, valores: [números da tabela], depositos: [{ n, valor, data: "AAAA-MM-DD" }] }
(function () {
  const MESES = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'];
  const MESES_LONGOS = ['Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho', 'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro'];
  const brl = (v) => 'R$ ' + Math.round(Number(v)).toLocaleString('pt-BR');
  const pctTxt = (v) => (Math.round(v * 10) / 10).toLocaleString('pt-BR') + '%';
  const dataBR = (s) => { const [a, m, d] = String(s).split('-'); return `${d}/${m}/${a}`; };
  const hojeISO = () => { const t = new Date(); return `${t.getFullYear()}-${String(t.getMonth() + 1).padStart(2, '0')}-${String(t.getDate()).padStart(2, '0')}`; };
  const somar = (a) => a.reduce((s, x) => s + Number(x), 0);

  // Números que todas as saídas usam.
  function calcular(d) {
    const valores = d.valores.map(Number);
    const total = somar(valores);
    const deps = d.depositos.map((x) => ({ n: Number(x.n), valor: Number(x.valor), data: String(x.data) }))
      .sort((a, b) => a.data.localeCompare(b.data) || a.n - b.n);
    const guardado = somar(deps.map((x) => x.valor));
    const ano = Number(d.ano);
    const hoje = new Date(), ini = new Date(ano, 0, 1), fim = new Date(ano + 1, 0, 1);
    const esperado = hoje < ini ? 0 : hoje >= fim ? total : Math.round(total * (hoje - ini) / (fim - ini));
    const porMes = MESES.map((_, i) => somar(deps.filter((x) => x.data.startsWith(`${ano}-${String(i + 1).padStart(2, '0')}`)).map((x) => x.valor)));
    const antes = somar(deps.filter((x) => x.data < `${ano}-01-01`).map((x) => x.valor));
    const depois = somar(deps.filter((x) => x.data >= `${ano + 1}-01-01`).map((x) => x.valor));
    const marcados = new Map(deps.map((x) => [x.n, x]));
    return { nome: String(d.nome), ano, valor: Number(d.valor), valores, total, deps, guardado, falta: Math.max(0, total - guardado),
      pct: total ? guardado / total * 100 : 0, esperado, hoje, ini, fim, porMes, antes, depois, marcados, media: total / 12 };
  }

  // ------------------------------------------------------------------ texto
  function texto(d) {
    const c = calcular(d);
    const linhas = [
      `*${c.nome}* 🐷`,
      `Já guardei ${brl(c.guardado)} de ${brl(c.total)} (${pctTxt(c.pct)}).`,
      c.falta > 0 ? `Faltam ${brl(c.falta)}: ${c.valores.length - c.deps.length} de ${c.valores.length} quadradinhos.` : 'META ALCANÇADA! 🎉',
    ];
    if (c.hoje >= c.ini && c.hoje < c.fim && c.falta > 0) {
      linhas.push(c.guardado >= c.esperado ? `Estou ${brl(c.guardado - c.esperado)} à frente do ritmo do ano 💪` : `Faltam ${brl(c.esperado - c.guardado)} para alcançar o ritmo do ano.`);
    }
    return linhas.join('\n');
  }

  // ------------------------------------------------------------------ zip
  const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
  const crc32 = (b) => { let c = 0xFFFFFFFF; for (let i = 0; i < b.length; i++) c = CRC[(c ^ b[i]) & 0xFF] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; };
  function zip(arquivos) {
    const enc = new TextEncoder();
    const partes = [], central = [];
    let pos = 0;
    const u16 = (v) => [v & 0xFF, (v >>> 8) & 0xFF];
    const u32 = (v) => [v & 0xFF, (v >>> 8) & 0xFF, (v >>> 16) & 0xFF, (v >>> 24) & 0xFF];
    const agora = new Date();
    const hora = (agora.getHours() << 11) | (agora.getMinutes() << 5) | (agora.getSeconds() >> 1);
    const dia = ((agora.getFullYear() - 1980) << 9) | ((agora.getMonth() + 1) << 5) | agora.getDate();
    for (const [nome, conteudo] of arquivos) {
      const n = enc.encode(nome), b = enc.encode(conteudo), crc = crc32(b);
      const cab = [...u32(0x04034B50), ...u16(20), ...u16(0x0800), ...u16(0), ...u16(hora), ...u16(dia), ...u32(crc), ...u32(b.length), ...u32(b.length), ...u16(n.length), ...u16(0)];
      partes.push(new Uint8Array(cab), n, b);
      central.push(new Uint8Array([...u32(0x02014B50), ...u16(20), ...u16(20), ...u16(0x0800), ...u16(0), ...u16(hora), ...u16(dia), ...u32(crc), ...u32(b.length), ...u32(b.length), ...u16(n.length), ...u16(0), ...u16(0), ...u16(0), ...u16(0), ...u32(0), ...u32(pos)]), n);
      pos += cab.length + n.length + b.length;
    }
    const tamCentral = central.reduce((s, p) => s + p.length, 0);
    const fim = new Uint8Array([...u32(0x06054B50), ...u16(0), ...u16(0), ...u16(arquivos.length), ...u16(arquivos.length), ...u32(tamCentral), ...u32(pos), ...u16(0)]);
    const todas = [...partes, ...central, fim];
    const out = new Uint8Array(todas.reduce((s, p) => s + p.length, 0));
    let o = 0; for (const p of todas) { out.set(p, o); o += p.length; }
    return out;
  }

  // ------------------------------------------------------------------ xlsx
  const esc = (s) => String(s).replace(/[&<>"]/g, (ch) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[ch])).replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, '');
  const col = (i) => { let s = ''; i++; while (i) { const r = (i - 1) % 26; s = String.fromCharCode(65 + r) + s; i = Math.floor((i - 1) / 26); } return s; };
  const serial = (iso) => { const [a, m, d] = String(iso).split('-').map(Number); return (Date.UTC(a, m - 1, d) - Date.UTC(1899, 11, 30)) / 864e5; };
  // Estilos: 0 normal, 1 moeda, 2 data, 3 porcentagem, 4 negrito, 5 riscado (verde), 6 título
  const S = { moeda: 1, data: 2, pct: 3, negrito: 4, verde: 5, titulo: 6 };

  function planilha(linhas, larguras) {
    const rows = linhas.map((cells, r) => {
      if (!cells) return '';
      const cs = cells.map((c, i) => {
        if (c === null || c === undefined || c === '') return '';
        const ref = col(i) + (r + 1);
        const o = typeof c === 'object' ? c : { v: c };
        const s = o.s ? ` s="${o.s}"` : '';
        if (o.f) return `<c r="${ref}"${s}><f>${esc(o.f)}</f><v>${Number(o.v) || 0}</v></c>`;
        if (typeof o.v === 'number') return `<c r="${ref}"${s}><v>${o.v}</v></c>`;
        return `<c r="${ref}"${s} t="inlineStr"><is><t xml:space="preserve">${esc(o.v)}</t></is></c>`;
      }).join('');
      return `<row r="${r + 1}">${cs}</row>`;
    }).join('');
    const cols = larguras.map((w, i) => `<col min="${i + 1}" max="${i + 1}" width="${w}" customWidth="1"/>`).join('');
    return `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><cols>${cols}</cols><sheetData>${rows}</sheetData></worksheet>`;
  }

  function xlsx(d) {
    const c = calcular(d);
    const k = c.deps.length;
    const hoje = hojeISO();
    const resumo = [
      [{ v: 'Desafio dos quadradinhos', s: S.titulo }],
      null,
      ['Meta', c.nome],
      ['Ano', c.ano],
      ['Valor da meta', { v: c.valor, s: S.moeda }],
      ['Total da tabela', { v: c.total, s: S.moeda }],
      ['Quadradinhos', c.valores.length],
      [{ v: 'Já entrou', s: S.negrito }, { v: c.guardado, s: S.moeda, f: "SUM('Depósitos'!C:C)" }],
      [{ v: 'Falta', s: S.negrito }, { v: c.falta, s: S.moeda, f: 'MAX(0,B6-B8)' }],
      ['% da meta', { v: c.total ? c.guardado / c.total : 0, s: S.pct, f: 'IF(B6=0,0,B8/B6)' }],
      ['Quadradinhos riscados', { v: k, f: "COUNT('Depósitos'!B:B)" }],
      ['Quadradinhos que faltam', { v: c.valores.length - k, f: 'B7-B11' }],
      ['Ritmo esperado até a data', { v: c.esperado, s: S.moeda }],
      ['Média necessária por mês', { v: c.media, s: S.moeda, f: 'B6/12' }],
      ['Gerado em', { v: serial(hoje), s: S.data }],
      null,
      ['Cada quadradinho vale o próprio número em reais. Os valores com fórmula se atualizam se você mudar a aba Depósitos.'],
    ];
    const depositos = [[{ v: 'Data', s: S.negrito }, { v: 'Quadradinho', s: S.negrito }, { v: 'Valor', s: S.negrito }],
      ...c.deps.map((x) => [{ v: serial(x.data), s: S.data }, x.n, { v: x.valor, s: S.moeda }])];
    const quadradinhos = [[{ v: 'Quadradinho', s: S.negrito }, { v: 'Valor', s: S.negrito }, { v: 'Situação', s: S.negrito }, { v: 'Data do depósito', s: S.negrito }],
      ...c.valores.map((v, i) => { const m = c.marcados.get(i + 1); return [i + 1, { v, s: S.moeda }, m ? { v: 'Riscado', s: S.verde } : 'Falta', m ? { v: serial(m.data), s: S.data } : '']; })];
    const meses = [[{ v: 'Mês', s: S.negrito }, { v: 'Entrou', s: S.negrito }, { v: 'Média necessária', s: S.negrito }, { v: 'Diferença', s: S.negrito }]];
    if (c.antes) meses.push([`Antes de ${c.ano}`, { v: c.antes, s: S.moeda }, '', '']);
    c.porMes.forEach((v, i) => { const r = meses.length + 1; meses.push([`${MESES_LONGOS[i]}/${c.ano}`, { v, s: S.moeda }, { v: c.media, s: S.moeda }, { v: v - c.media, s: S.moeda, f: `B${r}-C${r}` }]); });
    if (c.depois) meses.push([`Depois de ${c.ano}`, { v: c.depois, s: S.moeda }, '', '']);
    const ult = meses.length;
    meses.push([{ v: 'Total', s: S.negrito }, { v: c.guardado, s: S.moeda, f: `SUM(B2:B${ult})` }, { v: c.total, s: S.moeda, f: `SUM(C2:C${ult})` }, '']);

    const abas = [['Resumo', planilha(resumo, [30, 28])], ['Depósitos', planilha(depositos, [14, 14, 14])],
      ['Quadradinhos', planilha(quadradinhos, [14, 14, 12, 18])], ['Por mês', planilha(meses, [20, 14, 18, 14])]];
    const estilos = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
      + '<numFmts count="2"><numFmt numFmtId="164" formatCode="&quot;R$&quot;\\ #,##0"/><numFmt numFmtId="165" formatCode="dd/mm/yyyy"/></numFmts>'
      + '<fonts count="3"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="14"/><name val="Calibri"/></font></fonts>'
      + '<fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FFC6EFCE"/><bgColor indexed="64"/></patternFill></fill></fills>'
      + '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
      + '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
      + '<cellXfs count="7"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
      + '<xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>'
      + '<xf numFmtId="165" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>'
      + '<xf numFmtId="10" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>'
      + '<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
      + '<xf numFmtId="0" fontId="0" fillId="2" borderId="0" xfId="0" applyFill="1"/>'
      + '<xf numFmtId="0" fontId="2" fillId="0" borderId="0" xfId="0" applyFont="1"/></cellXfs>'
      + '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>';
    const arquivos = [
      ['[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
        + abas.map((_, i) => `<Override PartName="/xl/worksheets/sheet${i + 1}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>`).join('') + '</Types>'],
      ['_rels/.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>'],
      ['xl/workbook.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'
        + abas.map(([n], i) => `<sheet name="${esc(n)}" sheetId="${i + 1}" r:id="rId${i + 1}"/>`).join('') + '</sheets><calcPr calcId="191029" fullCalcOnLoad="1"/></workbook>'],
      ['xl/_rels/workbook.xml.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + abas.map((_, i) => `<Relationship Id="rId${i + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet${i + 1}.xml"/>`).join('')
        + `<Relationship Id="rId${abas.length + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>`],
      ['xl/styles.xml', estilos],
      ...abas.map(([, x], i) => [`xl/worksheets/sheet${i + 1}.xml`, x]),
    ];
    return zip(arquivos);
  }

  // ------------------------------------------------------------------ pdf
  // Larguras da Helvetica (1/1000 de ponto) para os caracteres 32 a 126.
  const LARG = [278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278, 556, 556, 556, 556, 556, 556, 556, 556, 556, 556, 278, 278, 584, 584, 584, 556, 1015, 667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833, 722, 778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 278, 278, 278, 469, 556, 333, 556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833, 556, 556, 556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500, 334, 260, 334, 584];
  const ESPECIAIS = { '\u2014': 0x97, '\u2013': 0x96, '\u2026': 0x85, '\u2022': 0x95, '\u201C': 0x93, '\u201D': 0x94, '\u2018': 0x91, '\u2019': 0x92, '\u20AC': 0x80 };
  function largura(s, tam, negrito) {
    let w = 0;
    for (const ch of String(s)) {
      const base = ch.normalize('NFD')[0];
      const cd = base.charCodeAt(0);
      w += cd >= 32 && cd <= 126 ? LARG[cd - 32] : cd === 0xA0 ? 278 : 556;
    }
    return w / 1000 * tam * (negrito ? 1.06 : 1);
  }
  function pdfTexto(s) {
    let out = '';
    for (const ch of String(s)) {
      const cp = ch.codePointAt(0);
      if (cp > 0xFFFF) continue; // emoji: a fonte padrão do PDF não tem
      let b = cp < 128 ? cp : ESPECIAIS[ch] || (cp >= 0xA0 && cp <= 0xFF ? cp : 63);
      if (b === 40 || b === 41 || b === 92) out += '\\' + String.fromCharCode(b);
      else if (b < 32 || b > 126) out += '\\' + b.toString(8).padStart(3, '0');
      else out += String.fromCharCode(b);
    }
    return out;
  }

  function pdf(d) {
    const c = calcular(d);
    const W = 595, H = 842, M = 40;
    const paginas = [];
    let ops = [];
    const nova = () => { ops = []; paginas.push(ops); };
    const cor = (hex, tipo) => { const n = parseInt(hex.slice(1), 16); ops.push(`${((n >> 16) & 255) / 255} ${((n >> 8) & 255) / 255} ${(n & 255) / 255} ${tipo}`); };
    const txt = (s, x, y, tam, o = {}) => {
      const w = largura(s, tam, o.negrito);
      const px = o.alinhar === 'centro' ? x - w / 2 : o.alinhar === 'direita' ? x - w : x;
      cor(o.cor || '#1F1F1F', 'rg');
      ops.push(`BT /${o.negrito ? 'F2' : 'F1'} ${tam} Tf ${px.toFixed(2)} ${(H - y).toFixed(2)} Td (${pdfTexto(s)}) Tj ET`);
    };
    const ret = (x, y, w, h, o = {}) => {
      if (o.preencher) cor(o.preencher, 'rg');
      if (o.borda) { cor(o.borda, 'RG'); ops.push(`${o.espessura || 0.6} w`); }
      ops.push(`${x.toFixed(2)} ${(H - y - h).toFixed(2)} ${w.toFixed(2)} ${h.toFixed(2)} re ${o.preencher && o.borda ? 'B' : o.preencher ? 'f' : 'S'}`);
    };
    const rodape = () => txt(`Gerado em ${dataBR(hojeISO())} · Desafio dos quadradinhos: cada quadradinho vale o próprio número em reais.`, W / 2, H - 22, 8, { alinhar: 'centro', cor: '#777777' });

    // Página 1: resumo e tabela de quadradinhos
    nova();
    txt('Desafio dos quadradinhos', M, 52, 22, { negrito: true });
    txt(c.nome, M, 76, 14, { negrito: true, cor: '#B4535A' });
    const kpis = [['Já entrou', brl(c.guardado)], ['Falta', brl(c.falta)], ['Da meta', pctTxt(c.pct)], ['Riscados', `${c.deps.length} de ${c.valores.length}`]];
    const kw = (W - 2 * M - 3 * 8) / 4;
    kpis.forEach(([r, v], i) => {
      const x = M + i * (kw + 8);
      ret(x, 92, kw, 48, { preencher: '#F6F3EE', borda: '#DDD6CC' });
      txt(r, x + 8, 108, 9, { cor: '#666666' });
      txt(v, x + 8, 130, 15, { negrito: true });
    });
    ret(M, 152, W - 2 * M, 8, { preencher: '#E4DED5' });
    if (c.pct > 0) ret(M, 152, (W - 2 * M) * Math.min(1, c.pct / 100), 8, { preencher: '#2E7D5B' });
    let linha = `A tabela soma ${brl(c.total)} · média necessária de ${brl(c.media)} por mês.`;
    if (c.hoje >= c.ini && c.hoje < c.fim) linha += c.guardado >= c.esperado ? ` ${brl(c.guardado - c.esperado)} à frente do ritmo.` : ` Faltam ${brl(c.esperado - c.guardado)} para o ritmo.`;
    txt(linha, M, 176, 9.5, { cor: '#444444' });

    const N = c.valores.length;
    const cols = N <= 200 ? 10 : N <= 450 ? 15 : 20;
    const linhasGrade = Math.ceil((N + 1) / cols);
    const topo = 192, alt = H - 40 - topo;
    const cw = (W - 2 * M) / cols;
    const ch = Math.min(cw * 0.62, alt / linhasGrade);
    const tam = Math.max(4, Math.min(10, ch * 0.5, cw * 0.32));
    c.valores.forEach((v, i) => {
      const r = Math.floor(i / cols), k = i % cols;
      const x = M + k * cw, y = topo + r * ch;
      const marcado = c.marcados.has(i + 1);
      ret(x, y, cw, ch, { preencher: marcado ? '#2E7D5B' : '#FFFFFF', borda: '#B9B2A8', espessura: 0.5 });
      txt(String(v), x + cw / 2, y + ch / 2 + tam * 0.35, tam, { alinhar: 'centro', cor: marcado ? '#FFFFFF' : '#222222' });
    });
    {
      const r = Math.floor(N / cols), k = N % cols;
      const x = M + k * cw, y = topo + r * ch, w = (cols - k) * cw;
      ret(x, y, w, ch, { preencher: '#F5C518', borda: '#B9B2A8', espessura: 0.5 });
      let t2 = Math.max(4, Math.min(11, ch * 0.5));
      while (largura('META ALCANÇADA!', t2, true) > w - 6 && t2 > 4) t2 -= 0.5;
      txt('META ALCANÇADA!', x + w / 2, y + ch / 2 + t2 * 0.35, t2, { alinhar: 'centro', negrito: true, cor: '#7A1F1F' });
    }
    rodape();

    // Página 2 em diante: por mês e lista de depósitos
    nova();
    let y = 52;
    txt('Quanto entrou por mês', M, y, 14, { negrito: true }); y += 22;
    const colsMes = [M, M + 200, M + 330, M + 470];
    const cab = (titulos) => { titulos.forEach((t, i) => txt(t, i === 0 ? colsMes[0] : colsMes[i] + 40, y, 9, { negrito: true, cor: '#666666', alinhar: i === 0 ? undefined : 'direita' })); y += 6; ret(M, y, W - 2 * M, 0.6, { preencher: '#CCCCCC' }); y += 14; };
    cab(['Mês', 'Entrou', 'Média necessária', 'Diferença']);
    const linhasMes = [];
    if (c.antes) linhasMes.push([`Antes de ${c.ano}`, c.antes, null]);
    c.porMes.forEach((v, i) => linhasMes.push([`${MESES_LONGOS[i]}/${c.ano}`, v, c.media]));
    if (c.depois) linhasMes.push([`Depois de ${c.ano}`, c.depois, null]);
    linhasMes.forEach(([m, v, med]) => {
      txt(m, colsMes[0], y, 10);
      txt(brl(v), colsMes[1] + 40, y, 10, { alinhar: 'direita' });
      if (med !== null) {
        txt(brl(med), colsMes[2] + 40, y, 10, { alinhar: 'direita', cor: '#666666' });
        const dif = v - med;
        txt((dif >= 0 ? '+' : '-') + brl(Math.abs(dif)), colsMes[3] + 40, y, 10, { alinhar: 'direita', cor: dif >= 0 ? '#2E7D5B' : '#B3261E' });
      }
      y += 16;
    });
    txt('Total', colsMes[0], y, 10, { negrito: true }); txt(brl(c.guardado), colsMes[1] + 40, y, 10, { negrito: true, alinhar: 'direita' });
    y += 34;

    txt('O que entrou', M, y, 14, { negrito: true }); y += 22;
    const cabDep = () => { txt('Data', M, y, 9, { negrito: true, cor: '#666666' }); txt('Quadradinho', M + 260, y, 9, { negrito: true, cor: '#666666', alinhar: 'direita' }); txt('Valor', W - M, y, 9, { negrito: true, cor: '#666666', alinhar: 'direita' }); y += 6; ret(M, y, W - 2 * M, 0.6, { preencher: '#CCCCCC' }); y += 14; };
    cabDep();
    if (!c.deps.length) { txt('Nenhum depósito ainda.', M, y, 10, { cor: '#666666' }); y += 16; }
    c.deps.forEach((x) => {
      if (y > H - 50) { rodape(); nova(); y = 52; txt('O que entrou (continuação)', M, y, 12, { negrito: true }); y += 20; cabDep(); }
      txt(dataBR(x.data), M, y, 10);
      txt(String(x.n), M + 260, y, 10, { alinhar: 'direita' });
      txt(brl(x.valor), W - M, y, 10, { alinhar: 'direita' });
      y += 15;
    });
    rodape();

    // Montagem do arquivo
    const objs = [];
    const add = (s) => { objs.push(s); return objs.length; };
    add('<< /Type /Catalog /Pages 2 0 R >>');
    add(''); // páginas, preenchido abaixo
    add('<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>');
    add('<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>');
    const ids = paginas.map((p) => {
      const conteudo = p.join('\n');
      const cid = add(`<< /Length ${conteudo.length} >>\nstream\n${conteudo}\nendstream`);
      return add(`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${W} ${H}] /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents ${cid} 0 R >>`);
    });
    objs[1] = `<< /Type /Pages /Kids [${ids.map((i) => `${i} 0 R`).join(' ')}] /Count ${ids.length} >>`;
    objs.push(`<< /Title (${pdfTexto(c.nome)}) /Producer (Desafio dos quadradinhos) >>`);
    const info = objs.length;
    let s = '%PDF-1.4\n';
    const offs = objs.map((o, i) => { const off = s.length; s += `${i + 1} 0 obj\n${o}\nendobj\n`; return off; });
    const xref = s.length;
    s += `xref\n0 ${objs.length + 1}\n0000000000 65535 f \n` + offs.map((o) => `${String(o).padStart(10, '0')} 00000 n \n`).join('');
    s += `trailer\n<< /Size ${objs.length + 1} /Root 1 0 R /Info ${info} 0 R >>\nstartxref\n${xref}\n%%EOF\n`;
    const out = new Uint8Array(s.length);
    for (let i = 0; i < s.length; i++) out[i] = s.charCodeAt(i) & 0xFF;
    return out;
  }

  const nomeArquivo = (d, ext) => {
    const base = String(d.nome).normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^A-Za-z0-9]+/g, '_').replace(/^_+|_+$/g, '') || 'desafio';
    return `${base}.${ext}`;
  };

  window.Exportar = { xlsx, pdf, texto, nomeArquivo };
})();
