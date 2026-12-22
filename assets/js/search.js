// サイト内検索。入力欄を触ったときに検索データを読み込み、題名・話題・要約から探す
{
  const form = document.querySelector('.find');
  const input = form.querySelector('input');
  const hits = form.querySelector('#hits');
  const norm = (s) => s.normalize('NFKC').toLowerCase();
  let loading = null;

  const load = () => (loading ??= fetch(form.dataset.index)
    .then((r) => { if (!r.ok) throw new Error(`検索データの取得に失敗 (${r.status})`); return r.json(); })
    .then((list) => list.map((d) => ({ ...d, nt: norm(d.t), ng: norm(d.g), ns: norm(d.s) })))
    .catch((e) => { loading = null; throw e; }));

  const say = (text) => {
    const p = document.createElement('p');
    p.textContent = text;
    hits.replaceChildren(p);
  };

  const search = async () => {
    const asked = input.value;
    const words = norm(asked).trim().split(/\s+/).filter(Boolean);
    if (!words.length) return hits.replaceChildren();
    let list;
    try {
      list = await load();
    } catch (e) {
      console.error(e);
      return say('検索データを読み込めませんでした。通信を確かめて、もう一度入力してください。');
    }
    if (input.value !== asked) return; // 読み込み中に入力が変わった
    const score = (d) => words.reduce((sum, w) =>
      sum + (d.nt.includes(w) ? 4 : d.ng.includes(w) ? 2 : d.ns.includes(w) ? 1 : -99), 0);
    const found = list.map((d) => ({ d, p: score(d) })).filter((x) => x.p > 0).sort((a, b) => b.p - a.p);
    if (!found.length) return say('見つかりませんでした。「家賃」「消費税」のように短いことばで試してください。');
    hits.replaceChildren(...found.slice(0, 8).map(({ d }) => {
      const a = document.createElement('a');
      a.href = d.u;
      a.textContent = d.t;
      return a;
    }));
  };

  input.addEventListener('focus', () => load().catch(() => {}), { once: true });
  input.addEventListener('input', search);
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    hits.querySelector('a')?.focus();
  });
  form.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') { hits.replaceChildren(); input.focus(); }
  });
}
