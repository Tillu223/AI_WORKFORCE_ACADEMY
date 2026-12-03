"use client";

import { useState, useEffect, useCallback } from "react";
import { useParams, useRouter } from "next/navigation";
import { useAuthStore } from "@/stores";
import { learningService, progressService } from "@/services/learningService";
import {
  Card,
  CardHeader,
  CardTitle,
  CardContent,
  Badge,
  Button,
  Skeleton,
  Progress,
} from "@/components/ui";
import { ROUTES } from "@/lib/constants";
import {
  ArrowLeftIcon,
  ClockIcon,
  CheckCircleIcon,
  XCircleIcon,
  ArrowRightIcon,
  ArrowLeftIcon as ArrowPrevIcon,
  ClipboardDocumentListIcon,
} from "@heroicons/react/24/outline";
import type { Assessment, AssessmentQuestion, AssessmentResult, MyAssessmentResult } from "@/types/learning";

type QuizState = "intro" | "in_progress" | "submitted" | "results";

function formatDate(dateString: string | null): string {
  if (!dateString) return "N/A";
  return new Date(dateString).toLocaleDateString("en-US", {
    year: "numeric",
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export default function AssessmentTakePage() {
  const params = useParams();
  const router = useRouter();
  const { user } = useAuthStore();
  const [assessment, setAssessment] = useState<Assessment | null>(null);
  const [questions, setQuestions] = useState<AssessmentQuestion[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [quizState, setQuizState] = useState<QuizState>("intro");
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [answers, setAnswers] = useState<Record<number, string>>({});
  const [timeRemaining, setTimeRemaining] = useState<number | null>(null);
  const [result, setResult] = useState<AssessmentResult | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [attemptHistory, setAttemptHistory] = useState<MyAssessmentResult | null>(null);

  const assessmentId = Number(params.id);

  useEffect(() => {
    if (!assessmentId || isNaN(assessmentId)) {
      setError("Invalid assessment ID");
      setIsLoading(false);
      return;
    }

    const loadAssessment = async () => {
      setIsLoading(true);
      setError(null);
      try {
        const [data, history] = await Promise.all([
          learningService.getAssessment(assessmentId),
          progressService.getMyAssessmentHistory(assessmentId).catch(() => null),
        ]);
        setAssessment(data);
        setAttemptHistory(history);
        if (data.time_limit_minutes) {
          setTimeRemaining(data.time_limit_minutes * 60);
        }
      } catch (err) {
        setError("Failed to load assessment");
        console.error(err);
      } finally {
        setIsLoading(false);
      }
    };

    loadAssessment();
  }, [assessmentId]);

  const handleSubmit = useCallback(async () => {
    if (!user || !assessment) return;

    setIsSubmitting(true);
    setError(null);
    try {
      // Note: user_id is now derived from JWT token on the backend
      const submissionResult = await learningService.submitAssessment(assessment.id, {
        answers,
      });
      setResult(submissionResult);
      setQuizState("results");
      // Refresh attempt history
      const history = await progressService.getMyAssessmentHistory(assessment.id).catch(() => null);
      setAttemptHistory(history);
    } catch (err) {
      setError("Failed to submit assessment. Please try again.");
      console.error(err);
    } finally {
      setIsSubmitting(false);
    }
  }, [user, assessment, answers]);

  useEffect(() => {
    if (quizState !== "in_progress" || timeRemaining === null) return;

    const timer = setInterval(() => {
      setTimeRemaining((prev) => {
        if (prev === null || prev <= 1) {
          handleSubmit();
          return 0;
        }
        return prev - 1;
      });
    }, 1000);

    return () => clearInterval(timer);
  }, [quizState, timeRemaining, handleSubmit]);

  const startQuiz = async () => {
    if (!assessment) return;

    try {
      const questionsData = await learningService.getAssessmentQuestions(assessment.id);
      setQuestions(questionsData.sort((a, b) => a.order - b.order));
      setQuizState("in_progress");
    } catch (err) {
      setError("Failed to load questions. Please try again.");
      console.error(err);
    }
  };

  const handleAnswerSelect = (questionId: number, answer: string) => {
    setAnswers((prev) => ({ ...prev, [questionId]: answer }));
  };

  const goToNextQuestion = () => {
    if (currentQuestionIndex < questions.length - 1) {
      setCurrentQuestionIndex((prev) => prev + 1);
    }
  };

  const goToPrevQuestion = () => {
    if (currentQuestionIndex > 0) {
      setCurrentQuestionIndex((prev) => prev - 1);
    }
  };

  const formatTime = (seconds: number): string => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, "0")}`;
  };

  if (!user) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <p className="text-secondary-600">Please log in to view this content.</p>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-8 w-48" />
        <Skeleton className="h-48 w-full" />
        <Skeleton className="h-64 w-full" />
      </div>
    );
  }

  if (error || !assessment) {
    return (
      <div className="space-y-4">
        <Button variant="ghost" onClick={() => router.back()}>
          <ArrowLeftIcon className="mr-2 h-4 w-4" />
          Back
        </Button>
        <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-700">
          {error || "Assessment not found"}
        </div>
      </div>
    );
  }

  if (quizState === "results" && result) {
    return (
      <div className="space-y-6">
        <Card>
          <CardContent className="pt-6 pb-6">
            <div className="text-center">
              {result.passed ? (
                <div className="mb-4">
                  <div className="mx-auto w-16 h-16 rounded-full bg-green-100 flex items-center justify-center mb-4">
                    <CheckCircleIcon className="h-10 w-10 text-green-600" />
                  </div>
                  <h1 className="text-2xl font-bold text-green-700">
                    Congratulations! You Passed!
                  </h1>
                </div>
              ) : (
                <div className="mb-4">
                  <div className="mx-auto w-16 h-16 rounded-full bg-red-100 flex items-center justify-center mb-4">
                    <XCircleIcon className="h-10 w-10 text-red-600" />
                  </div>
                  <h1 className="text-2xl font-bold text-red-700">
                    Not Quite There Yet
                  </h1>
                </div>
              )}
              <p className="text-secondary-600 mb-6">{assessment.title}</p>

              <div className="max-w-md mx-auto space-y-4">
                <div className="rounded-lg bg-secondary-50 p-4">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-secondary-600">Your Score</span>
                    <span className="text-2xl font-bold text-secondary-900">
                      {result.score} / {result.total_points}
                    </span>
                  </div>
                  <Progress
                    value={(result.score / result.total_points) * 100}
                    className="h-3"
                  />
                  <p className="text-sm text-secondary-500 mt-2">
                    {Math.round((result.score / result.total_points) * 100)}% correct
                    (Passing: {assessment.passing_score}%)
                  </p>
                </div>

                <div className="flex flex-col gap-3">
                  {!result.passed && assessment.max_attempts && (
                    <Button variant="primary" onClick={() => {
                      setQuizState("intro");
                      setAnswers({});
                      setCurrentQuestionIndex(0);
                      if (assessment.time_limit_minutes) {
                        setTimeRemaining(assessment.time_limit_minutes * 60);
                      }
                    }}>
                      Try Again
                    </Button>
                  )}
                  <Button
                    variant="outline"
                    onClick={() => router.push(ROUTES.TRAINEE.ASSESSMENTS)}
                  >
                    Back to Assessments
                  </Button>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    );
  }

  if (quizState === "in_progress") {
    const currentQuestion = questions[currentQuestionIndex];
    const answeredCount = Object.keys(answers).length;
    const progressPercentage = ((currentQuestionIndex + 1) / questions.length) * 100;

    return (
      <div className="space-y-6">
        {/* Timer and Progress */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <span className="text-sm font-medium text-secondary-700">
              Question {currentQuestionIndex + 1} of {questions.length}
            </span>
            <Progress value={progressPercentage} className="w-32" />
          </div>
          {timeRemaining !== null && (
            <div
              className={`flex items-center gap-2 font-mono text-lg ${
                timeRemaining < 60 ? "text-red-600" : "text-secondary-700"
              }`}
            >
              <ClockIcon className="h-5 w-5" />
              {formatTime(timeRemaining)}
            </div>
          )}
        </div>

        {/* Question Card */}
        <Card>
          <CardContent className="pt-6">
            {currentQuestion && (
              <div className="space-y-6">
                <div>
                  <Badge variant="info" className="mb-3">
                    {currentQuestion.points} point{currentQuestion.points !== 1 ? "s" : ""}
                  </Badge>
                  <h2 className="text-xl font-medium text-secondary-900">
                    {currentQuestion.question_text}
                  </h2>
                </div>

                {/* Answer Options */}
                <div className="space-y-3">
                  {currentQuestion.question_type === "multiple_choice" &&
                    currentQuestion.options?.map((option, index) => (
                      <button
                        key={index}
                        onClick={() => handleAnswerSelect(currentQuestion.id, option)}
                        className={`w-full text-left p-4 rounded-lg border-2 transition-colors ${
                          answers[currentQuestion.id] === option
                            ? "border-primary-500 bg-primary-50"
                            : "border-secondary-200 hover:border-secondary-300 hover:bg-secondary-50"
                        }`}
                      >
                        <span className="font-medium mr-3">
                          {String.fromCharCode(65 + index)}.
                        </span>
                        {option}
                      </button>
                    ))}

                  {currentQuestion.question_type === "true_false" && (
                    <>
                      {["True", "False"].map((option) => (
                        <button
                          key={option}
                          onClick={() => handleAnswerSelect(currentQuestion.id, option)}
                          className={`w-full text-left p-4 rounded-lg border-2 transition-colors ${
                            answers[currentQuestion.id] === option
                              ? "border-primary-500 bg-primary-50"
                              : "border-secondary-200 hover:border-secondary-300 hover:bg-secondary-50"
                          }`}
                        >
                          {option}
                        </button>
                      ))}
                    </>
                  )}

                  {(currentQuestion.question_type === "short_answer" ||
                    currentQuestion.question_type === "essay") && (
                    <textarea
                      value={answers[currentQuestion.id] || ""}
                      onChange={(e) =>
                        handleAnswerSelect(currentQuestion.id, e.target.value)
                      }
                      rows={currentQuestion.question_type === "essay" ? 6 : 3}
                      className="w-full rounded-lg border border-secondary-300 px-4 py-3 text-secondary-900 placeholder-secondary-400 focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20"
                      placeholder="Type your answer here..."
                    />
                  )}
                </div>

                {/* Navigation */}
                <div className="flex items-center justify-between pt-4 border-t border-secondary-200">
                  <Button
                    variant="outline"
                    onClick={goToPrevQuestion}
                    disabled={currentQuestionIndex === 0}
                  >
                    <ArrowPrevIcon className="mr-2 h-4 w-4" />
                    Previous
                  </Button>
                  <span className="text-sm text-secondary-500">
                    {answeredCount} of {questions.length} answered
                  </span>
                  {currentQuestionIndex === questions.length - 1 ? (
                    <Button
                      variant="primary"
                      onClick={handleSubmit}
                      disabled={isSubmitting}
                    >
                      {isSubmitting ? "Submitting..." : "Submit Quiz"}
                    </Button>
                  ) : (
                    <Button variant="primary" onClick={goToNextQuestion}>
                      Next
                      <ArrowRightIcon className="ml-2 h-4 w-4" />
                    </Button>
                  )}
                </div>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Question Navigator */}
        <Card>
          <CardContent className="py-4">
            <p className="text-sm font-medium text-secondary-700 mb-3">
              Question Navigator
            </p>
            <div className="flex flex-wrap gap-2">
              {questions.map((q, index) => (
                <button
                  key={q.id}
                  onClick={() => setCurrentQuestionIndex(index)}
                  className={`w-10 h-10 rounded-lg text-sm font-medium transition-colors ${
                    index === currentQuestionIndex
                      ? "bg-primary-600 text-white"
                      : answers[q.id]
                      ? "bg-green-100 text-green-700 border border-green-300"
                      : "bg-secondary-100 text-secondary-600 hover:bg-secondary-200"
                  }`}
                >
                  {index + 1}
                </button>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" onClick={() => router.back()}>
          <ArrowLeftIcon className="mr-2 h-4 w-4" />
          Back
        </Button>
      </div>

      {/* Assessment Info */}
      <Card>
        <CardContent className="pt-6">
          <div className="text-center max-w-2xl mx-auto">
            <div className="mx-auto w-16 h-16 rounded-full bg-primary-100 flex items-center justify-center mb-4">
              <ClockIcon className="h-8 w-8 text-primary-600" />
            </div>
            <h1 className="text-2xl font-bold text-secondary-900 mb-2">
              {assessment.title}
            </h1>
            <p className="text-secondary-600 mb-6">{assessment.description}</p>

            <div className="grid grid-cols-3 gap-4 max-w-md mx-auto mb-6">
              <div className="rounded-lg bg-secondary-50 p-4">
                <p className="text-2xl font-bold text-secondary-900">
                  {assessment.time_limit_minutes}
                </p>
                <p className="text-sm text-secondary-500">Minutes</p>
              </div>
              <div className="rounded-lg bg-secondary-50 p-4">
                <p className="text-2xl font-bold text-secondary-900">
                  {assessment.passing_score}%
                </p>
                <p className="text-sm text-secondary-500">To Pass</p>
              </div>
              <div className="rounded-lg bg-secondary-50 p-4">
                <p className="text-2xl font-bold text-secondary-900">
                  {assessment.max_attempts || "∞"}
                </p>
                <p className="text-sm text-secondary-500">Attempts</p>
              </div>
            </div>

            <div className="rounded-lg bg-yellow-50 border border-yellow-200 p-4 mb-6 text-left">
              <h3 className="font-medium text-yellow-800 mb-2">Before you begin:</h3>
              <ul className="text-sm text-yellow-700 space-y-1">
                <li>• You have {assessment.time_limit_minutes} minutes to complete this quiz</li>
                <li>• The timer starts when you click &quot;Start Quiz&quot;</li>
                <li>• You need {assessment.passing_score}% to pass</li>
                <li>• You can navigate between questions before submitting</li>
              </ul>
            </div>

            <Button variant="primary" size="lg" onClick={startQuiz}>
              Start Quiz
              <ArrowRightIcon className="ml-2 h-5 w-5" />
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Attempt History */}
      {attemptHistory && attemptHistory.attempts && attemptHistory.attempts.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <ClipboardDocumentListIcon className="h-5 w-5" />
              Previous Attempts ({attemptHistory.total_attempts} total)
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {attemptHistory.is_passed && (
                <div className="rounded-lg bg-green-50 border border-green-200 p-3 mb-4">
                  <div className="flex items-center gap-2">
                    <CheckCircleIcon className="h-5 w-5 text-green-600" />
                    <span className="text-green-700 font-medium">
                      You&apos;ve passed this assessment! Best score: {attemptHistory.best_score} ({attemptHistory.best_percentage?.toFixed(0)}%)
                    </span>
                  </div>
                </div>
              )}
              {attemptHistory.attempts.map((attempt, index) => (
                <div
                  key={index}
                  className="rounded-lg border border-secondary-200 p-4"
                >
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm text-secondary-500">
                      Attempt {attemptHistory.total_attempts - index} - {formatDate(attempt.completed_at)}
                    </span>
                    {attempt.is_passed ? (
                      <Badge variant="success">Passed</Badge>
                    ) : (
                      <Badge variant="error">Not Passed</Badge>
                    )}
                  </div>
                  <div className="flex items-center justify-between">
                    <div className="flex-1">
                      <Progress
                        value={attempt.percentage}
                        className="h-2"
                      />
                    </div>
                    <span className="ml-4 text-sm font-medium text-secondary-700">
                      {attempt.score}/{attempt.max_score} ({attempt.percentage.toFixed(0)}%)
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
