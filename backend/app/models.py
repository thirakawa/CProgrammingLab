from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float, Boolean, UniqueConstraint
from sqlalchemy.orm import relationship
from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, nullable=False, default="student")  # teacher / student
    is_superadmin = Column(Boolean, nullable=False, default=False, server_default="0")
    created_at = Column(DateTime, default=datetime.utcnow)

    submissions = relationship("Submission", back_populates="user")
    problems = relationship("Problem", back_populates="creator")
    assignments = relationship("Assignment", back_populates="creator")


class Problem(Base):
    __tablename__ = "problems"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    # コード制約（None = 無制限）
    max_vars = Column(Integer, nullable=True)
    max_arrays = Column(Integer, nullable=True)
    max_pointers = Column(Integer, nullable=True)
    max_loops = Column(Integer, nullable=True)
    max_ifs = Column(Integer, nullable=True)
    # 下限制約（None = 下限なし。0 は保存時に None へ正規化）
    min_vars = Column(Integer, nullable=True)
    min_arrays = Column(Integer, nullable=True)
    min_pointers = Column(Integer, nullable=True)
    min_loops = Column(Integer, nullable=True)
    min_ifs = Column(Integer, nullable=True)
    # 下限不足時の挙動: deduct（減点）/ reject（提出拒否）
    constraint_mode = Column(String, nullable=False, default="deduct", server_default="deduct")
    # True のとき、malloc/calloc/realloc を使っているのに free が無いコードを違反とする（constraint_mode に従い減点/提出拒否）
    require_free = Column(Boolean, nullable=False, default=False, server_default="0")
    # 問題タイプ: program（main を含む完全なプログラム）/ function（関数定義型。harness_code と結合して採点）
    problem_type = Column(String, nullable=False, default="program", server_default="program")
    # 学生のエディタの初期コード（関数のひな形・構造体定義など。公開）
    template_code = Column(Text, nullable=True)
    # 採点用ハーネス（main を含むテスト用C言語ソース。学生には非公開）
    harness_code = Column(Text, nullable=True)
    # True のとき、ハーネスを学生にも読み取り専用で表示する（既定は非公開）
    harness_public = Column(Boolean, nullable=False, default=False, server_default="0")
    # 正誤判定の対象: stdout（標準出力のみ）/ files（出力ファイルのみ）/ both（両方）
    output_mode = Column(String, nullable=False, default="stdout", server_default="stdout")

    @property
    def public_harness(self) -> str | None:
        """学生に返すハーネス（関数定義型で公開設定のときだけ）"""
        return self.harness_code if self.harness_public and self.active_harness else None

    @property
    def active_harness(self) -> str | None:
        """ジャッジに渡すハーネス（関数定義型のときだけ有効）"""
        return self.harness_code if self.problem_type == "function" and self.harness_code else None

    creator = relationship("User", back_populates="problems")
    test_cases = relationship("TestCase", back_populates="problem", order_by="TestCase.order_index", cascade="all, delete-orphan")
    sample_cases = relationship("SampleCase", back_populates="problem", order_by="SampleCase.order_index", cascade="all, delete-orphan")
    assignments = relationship("Assignment", back_populates="problem")


class TestCase(Base):
    __tablename__ = "test_cases"

    id = Column(Integer, primary_key=True, index=True)
    problem_id = Column(Integer, ForeignKey("problems.id"), nullable=False)
    input = Column(Text, nullable=False, default="")
    expected_output = Column(Text, nullable=False)
    order_index = Column(Integer, nullable=False, default=0)

    problem = relationship("Problem", back_populates="test_cases")
    submission_results = relationship("SubmissionResult", back_populates="test_case", cascade="all, delete-orphan")
    files = relationship("TestCaseFile", back_populates="test_case", order_by="TestCaseFile.id", cascade="all, delete-orphan")


class TestCaseFile(Base):
    """テストケース実行時にソース・実行ファイルと同じディレクトリに配置するファイル（*.txt, *.csv）"""
    __tablename__ = "test_case_files"

    id = Column(Integer, primary_key=True, index=True)
    test_case_id = Column(Integer, ForeignKey("test_cases.id"), nullable=False)
    filename = Column(String, nullable=False)
    content = Column(Text, nullable=False, default="")
    # input: 実行前に配置する入力ファイル / output: プログラムが書き出すべきファイルの期待内容（実行後に比較）
    role = Column(String, nullable=False, default="input", server_default="input")

    test_case = relationship("TestCase", back_populates="files")


class SampleCase(Base):
    """学生に公開する入出力例（本番テストケースとは別）"""
    __tablename__ = "sample_cases"

    id = Column(Integer, primary_key=True, index=True)
    problem_id = Column(Integer, ForeignKey("problems.id"), nullable=False)
    input = Column(Text, nullable=False, default="")
    expected_output = Column(Text, nullable=False)
    order_index = Column(Integer, nullable=False, default=0)

    problem = relationship("Problem", back_populates="sample_cases")
    files = relationship("SampleCaseFile", back_populates="sample_case", order_by="SampleCaseFile.id", cascade="all, delete-orphan")


class SampleCaseFile(Base):
    """サンプルケース実行時にソース・実行ファイルと同じディレクトリに配置するファイル（*.txt, *.csv）"""
    __tablename__ = "sample_case_files"

    id = Column(Integer, primary_key=True, index=True)
    sample_case_id = Column(Integer, ForeignKey("sample_cases.id"), nullable=False)
    filename = Column(String, nullable=False)
    content = Column(Text, nullable=False, default="")
    # input: 実行前に配置する入力ファイル / output: プログラムが書き出すべきファイルの期待内容（実行後に比較）
    role = Column(String, nullable=False, default="input", server_default="input")

    sample_case = relationship("SampleCase", back_populates="files")


class Assignment(Base):
    __tablename__ = "assignments"
    # 削除後にIDが再利用されるのを防ぐ（削除済み課題のAssignmentStart/Submissionが
    # 同じIDの新しい課題に誤って結びつく事故を防止するため）
    __table_args__ = {"sqlite_autoincrement": True}

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    problem_id = Column(Integer, ForeignKey("problems.id"), nullable=False)
    class_id = Column(Integer, ForeignKey("classes.id"), nullable=True)
    open_at = Column(DateTime, nullable=False)
    close_at = Column(DateTime, nullable=False)
    start_deadline = Column(DateTime, nullable=True)  # この時刻までに開始しないとアクセス不可（NULL = 制限なし）
    # 前提課題: この課題で全テストケース正解（status == accepted）の提出がある学生だけが開始できる（NULL = 前提なし）
    prerequisite_assignment_id = Column(Integer, ForeignKey("assignments.id"), nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    problem = relationship("Problem", back_populates="assignments")
    class_ = relationship("Class", foreign_keys=[class_id])
    prerequisite = relationship("Assignment", remote_side=[id], foreign_keys=[prerequisite_assignment_id])
    creator = relationship("User", back_populates="assignments")
    submissions = relationship("Submission", back_populates="assignment")

    @property
    def prerequisite_title(self) -> str | None:
        return self.prerequisite.title if self.prerequisite else None

    @property
    def problem_title(self) -> str | None:
        return self.problem.title if self.problem else None


class Submission(Base):
    __tablename__ = "submissions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    problem_id = Column(Integer, ForeignKey("problems.id"), nullable=False)
    assignment_id = Column(Integer, ForeignKey("assignments.id"), nullable=True)
    code = Column(Text, nullable=False)
    status = Column(String, nullable=False, default="pending")
    score = Column(Float, nullable=False, default=0.0)
    submitted_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)        # 解答開始時刻
    elapsed_seconds = Column(Integer, nullable=True)    # 解答所要秒数
    compile_warnings = Column(Text, nullable=True)      # コンパイル警告
    score_detail = Column(Text, nullable=True)          # JSON形式の点数内訳

    user = relationship("User", back_populates="submissions")
    problem = relationship("Problem")
    assignment = relationship("Assignment", back_populates="submissions")
    results = relationship("SubmissionResult", back_populates="submission", cascade="all, delete-orphan")

    @property
    def username(self) -> str | None:
        return self.user.username if self.user else None


class SubmissionResult(Base):
    __tablename__ = "submission_results"

    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(Integer, ForeignKey("submissions.id"), nullable=False)
    test_case_id = Column(Integer, ForeignKey("test_cases.id"), nullable=False)
    status = Column(String, nullable=False)
    output = Column(Text, nullable=False, default="")
    time_ms = Column(Integer, nullable=True)

    submission = relationship("Submission", back_populates="results")
    test_case = relationship("TestCase", back_populates="submission_results")


class Class(Base):
    __tablename__ = "classes"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, unique=True)
    description = Column(Text, nullable=False, default="")
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    creator = relationship("User", foreign_keys=[created_by])
    members = relationship("ClassMember", back_populates="class_", cascade="all, delete-orphan")


class AssignmentStart(Base):
    """学生が課題ページを最初に開いた時刻を記録する"""
    __tablename__ = "assignment_starts"

    id = Column(Integer, primary_key=True, index=True)
    assignment_id = Column(Integer, ForeignKey("assignments.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    started_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    __table_args__ = (UniqueConstraint("assignment_id", "user_id"),)


class ClassMember(Base):
    __tablename__ = "class_members"

    class_id = Column(Integer, ForeignKey("classes.id"), primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)

    class_ = relationship("Class", back_populates="members")
    student = relationship("User")
