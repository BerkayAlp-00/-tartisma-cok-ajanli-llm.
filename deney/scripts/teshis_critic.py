"""K4b teşhis (şef, 2026-10-13): Critic gerekçeyi content'e yazıyor mu? H01 duman kayıtlarındaki tur-0 çözümleriyle
critic-genel-v1 ile aday bir 'görünür gerekçe' biçimini karşılaştırır. Kapıya/leaderboard'a girmez."""
import json, sys, re
sys.path.insert(0, 'scripts')
import llm_istemci as LI, promptlar as PR
ADAY_SON = ("Write your review in your visible response, not only in your private reasoning. For each solution, write "
            "a line starting with \"Review 1:\", \"Review 2:\" or \"Review 3:\" followed by one to three sentences that "
            "state whether its final answer is correct and, if it is not, the specific mistake. Judge a correct "
            "solution as CORRECT; it is perfectly acceptable for all three solutions to be correct. Do not give a "
            "final answer of your own and do not use \\boxed.\n\n"
            "End your response with exactly these three lines, writing either CORRECT or INCORRECT after each colon:\n"
            "VERDICT 1:\nVERDICT 2:\nVERDICT 3:")
recs = [json.loads(l) for l in open('runs/20261013-142044_h01-duman_s0/predictions.jsonl')]
ist = LI.LLMIstemci()
out = []
for r in recs:
    t0 = r['turlar'][0]['cagrilar']
    soru = next(json.loads(l)['question'] for l in open('data/splits/smoke20.jsonl') if json.loads(l)['id'] == r['id'])
    coz = [c['content'] if c['done_reason'] != 'length' and c['content'] else '(This agent did not finish its solution.)'
           for c in t0 if c['rol'].startswith('solver')]
    m_v1 = PR.debate_mesaj('critic_genel', soru, coz)
    metin = m_v1[-1]['content']
    bas = metin[:metin.index('For each solution, briefly explain')]
    m_aday = [{"role": "user", "content": bas + ADAY_SON}]
    for ad, m in (('v1', m_v1), ('aday', m_aday)):
        s = ist.sohbet(m, seed=777)
        out.append({'id': r['id'], 'surum': ad, 'content': s.content, 'eval_count': s.eval_count,
                    'done_reason': s.done_reason})
        print(f"== {r['id']} {ad} eval={s.eval_count} content_karakter={len(s.content)}\n{s.content[:700]}\n")
json.dump(out, open('sonuclar/teshis-critic-gerekce.json', 'w'), ensure_ascii=False, indent=1)
