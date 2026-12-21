'use client'

import type { FileCheckResult } from '@/lib/api'
import { FILE_STATUS_LABEL } from '@/lib/problemType'

/** 出力ファイルの判定結果（期待内容と実際の内容の比較）。サンプル実行・動作確認で使う */
export default function FileCheckList({ files }: { files?: FileCheckResult[] }) {
  if (!files || files.length === 0) return null
  return (
    <div className="mt-2 space-y-2">
      {files.map((f) => {
        const ok = f.status === 'ok'
        return (
          <div key={f.filename} className="border rounded p-2 bg-white">
            <p className="text-xs mb-1">
              <span className="font-mono font-medium">{f.filename}</span>{' '}
              <span className={ok ? 'text-green-600 font-semibold' : 'text-red-600 font-semibold'}>
                {FILE_STATUS_LABEL[f.status] ?? f.status}
              </span>
            </p>
            {!ok && (f.status === 'wrong') && (
              <div className="grid grid-cols-2 gap-2">
                <div>
                  <p className="text-xs text-gray-400">期待するファイルの内容</p>
                  <pre className="text-xs bg-gray-50 rounded p-1.5 font-mono whitespace-pre-wrap">{f.expected}</pre>
                </div>
                <div>
                  <p className="text-xs text-gray-400">実際のファイルの内容</p>
                  <pre className="text-xs bg-gray-50 rounded p-1.5 font-mono whitespace-pre-wrap">{f.actual || '（空）'}</pre>
                </div>
              </div>
            )}
          </div>
        )
      })}
    </div>
  )
}
