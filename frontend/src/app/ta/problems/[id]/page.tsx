'use client'

import { useEffect, useState } from 'react'
import { useParams, useRouter } from 'next/navigation'
import { apiGetProblem, type Problem, type CaseFile } from '@/lib/api'
import MarkdownRenderer from '@/components/MarkdownRenderer'
import { CONSTRAINT_ITEMS, formatRange } from '@/lib/constraints'
import { OUTPUT_MODE_LABEL, PROBLEM_TYPE_LABEL } from '@/lib/problemType'

function CaseListReadOnly({
  title,
  badge,
  cases,
}: {
  title: string
  badge?: string
  cases: { id: number; input: string; expected_output: string; files: CaseFile[] }[]
}) {
  return (
    <div className="bg-white rounded-lg shadow p-6">
      <div className="flex items-center gap-2 mb-4">
        <h2 className="text-lg font-semibold">{title}</h2>
        {badge && <span className="text-xs bg-gray-100 text-gray-500 px-2 py-0.5 rounded">{badge}</span>}
      </div>
      <div className="space-y-3">
        {cases.length === 0 && (
          <p className="text-gray-400 text-sm">まだありません</p>
        )}
        {cases.map((c, i) => (
          <div key={c.id} className="border rounded p-3">
            <span className="text-xs text-gray-500">#{i + 1}</span>
            <div className="grid grid-cols-2 gap-4 mt-1">
              <div>
                <p className="text-xs text-gray-400 mb-1">入力</p>
                <pre className="text-sm bg-gray-50 rounded p-2 font-mono whitespace-pre-wrap">{c.input || '（なし）'}</pre>
              </div>
              <div>
                <p className="text-xs text-gray-400 mb-1">期待出力</p>
                <pre className="text-sm bg-gray-50 rounded p-2 font-mono whitespace-pre-wrap">{c.expected_output}</pre>
              </div>
              {c.files.length > 0 && (
                <div className="col-span-2">
                  <p className="text-xs text-gray-400 mb-1">添付ファイル</p>
                  <div className="space-y-2">
                    {c.files.map(f => (
                      <div key={f.id}>
                        <span className={`text-xs px-2 py-0.5 rounded font-mono ${f.role === 'output' ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-600'}`}>
                          {f.filename}{f.role === 'output' ? '（期待する出力）' : ''}
                        </span>
                        <pre className="text-xs bg-gray-50 rounded p-2 font-mono whitespace-pre-wrap mt-1">{f.content}</pre>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

export default function TaProblemDetailPage() {
  const { id } = useParams<{ id: string }>()
  const router = useRouter()
  const [problem, setProblem] = useState<Problem | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    apiGetProblem(Number(id)).then(setProblem).catch(e => setError(e instanceof Error ? e.message : 'エラー'))
  }, [id])

  if (error) return <p className="text-red-500">{error}</p>
  if (!problem) return <p className="text-gray-400">読み込み中...</p>

  const constraints = CONSTRAINT_ITEMS.map(it => ({
    label: it.label,
    value: formatRange(problem[`min_${it.key}`], problem[`max_${it.key}`]),
  }))

  return (
    <div className="max-w-3xl space-y-8">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">{problem.title}</h1>
        <button type="button" onClick={() => router.back()} className="border rounded px-4 py-2 text-sm hover:bg-gray-50">
          戻る
        </button>
      </div>

      <div className="bg-white rounded-lg shadow p-6 space-y-5">
        <div>
          <p className="text-sm font-medium mb-1">問題文</p>
          <div className="border rounded px-3 py-2 bg-gray-50">
            <MarkdownRenderer content={problem.description} />
          </div>
        </div>

        <div>
          <p className="text-sm font-medium mb-1">問題タイプ</p>
          <p className="text-sm">{PROBLEM_TYPE_LABEL[problem.problem_type ?? 'program']}</p>
        </div>

        <div>
          <p className="text-sm font-medium mb-1">正誤判定の対象</p>
          <p className="text-sm">{OUTPUT_MODE_LABEL[problem.output_mode ?? 'stdout']}</p>
        </div>

        {problem.template_code && (
          <div>
            <p className="text-sm font-medium mb-1">エディタの初期コード</p>
            <pre className="text-xs bg-gray-50 border rounded p-3 font-mono whitespace-pre-wrap">{problem.template_code}</pre>
          </div>
        )}

        {problem.problem_type === 'function' && problem.harness_code && (
          <div>
            <p className="text-sm font-medium mb-1">採点用ハーネス <span className="text-xs text-gray-400 font-normal">{problem.harness_public ? '（学生にも公開）' : '（学生には非公開）'}</span></p>
            <pre className="text-xs bg-gray-50 border rounded p-3 font-mono whitespace-pre-wrap">{problem.harness_code}</pre>
          </div>
        )}

        <div>
          <p className="text-sm font-medium mb-2">コード制約</p>
          <div className="grid grid-cols-5 gap-3">
            {constraints.map(c => (
              <div key={c.label}>
                <p className="text-xs text-gray-500 mb-1">{c.label}</p>
                <p className="text-sm">{c.value ?? '制約なし'}</p>
              </div>
            ))}
          </div>
          <p className="text-xs text-gray-500 mt-2">
            下限不足時：{problem.constraint_mode === 'reject' ? '提出を拒否' : '減点'}（上限超過は常に減点）
            ／ free の呼び出し必須：{problem.require_free ? 'あり（malloc/calloc/realloc があるのに free が無いと違反）' : 'なし'}
          </p>
        </div>
      </div>

      <CaseListReadOnly
        title="サンプルケース"
        badge="学生に公開される入出力例"
        cases={problem.sample_cases ?? []}
      />

      <CaseListReadOnly
        title="テストケース"
        badge="採点用（学生には非公開）"
        cases={problem.test_cases ?? []}
      />
    </div>
  )
}
