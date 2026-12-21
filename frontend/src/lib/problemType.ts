import type { OutputMode, Problem, ProblemType } from '@/lib/api'

/** 問題タイプ・初期コード・採点用ハーネスの入力フォーム（問題の作成・編集で共用） */
export interface TypeForm {
  problem_type: ProblemType
  template_code: string
  harness_code: string
  harness_public: boolean
  output_mode: OutputMode
}

export const emptyTypeForm = (): TypeForm => ({ problem_type: 'program', template_code: '', harness_code: '', harness_public: false, output_mode: 'stdout' })

export const typeFormFromProblem = (p: Problem): TypeForm => ({
  problem_type: p.problem_type ?? 'program',
  template_code: p.template_code ?? '',
  harness_code: p.harness_code ?? '',
  harness_public: p.harness_public ?? false,
  output_mode: p.output_mode ?? 'stdout',
})

export function validateTypeForm(f: TypeForm): string | null {
  if (f.problem_type === 'function') {
    if (!f.harness_code.trim()) return '関数定義型の問題には採点用ハーネス（main関数を含むCコード）が必要です'
    if (!/\bmain\s*\(/.test(f.harness_code)) return '採点用ハーネスに main 関数が見つかりません'
  }
  return null
}

export const typeFormToPayload = (f: TypeForm) => ({
  problem_type: f.problem_type,
  template_code: f.template_code.trim() ? f.template_code : null,
  harness_code: f.harness_code.trim() ? f.harness_code : null,
  harness_public: f.harness_public,
  output_mode: f.output_mode,
})

export const PROBLEM_TYPE_LABEL: Record<ProblemType, string> = {
  program: 'プログラム作成型',
  function: '関数定義型',
}

export const HARNESS_EXAMPLE = `#include <stdio.h>

int max2(int a, int b);   // 学生に定義させる関数のプロトタイプ

int main(void) {
    int a, b;
    scanf("%d %d", &a, &b);
    printf("%d\\n", max2(a, b));   // 結果を表示（期待出力はテストケースに書く）
    return 0;
}
`

export const OUTPUT_MODE_LABEL: Record<OutputMode, string> = {
  stdout: '標準出力のみ',
  files: '出力ファイルのみ',
  both: '標準出力と出力ファイルの両方',
}

/** 出力ファイルの状態を学生向けに説明する */
export const FILE_STATUS_LABEL: Record<string, string> = {
  ok: '一致',
  wrong: '内容が違います',
  missing: 'ファイルが作成されていません',
  too_large: 'ファイルが大きすぎます',
  invalid: '通常のファイルではありません',
}
