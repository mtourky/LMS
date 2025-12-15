import React, { useState } from 'react';
import { Box, Typography, Paper, Radio, RadioGroup, FormControlLabel, Button, Divider, Alert } from '@mui/material';
import { Quiz as QuizIcon } from '@mui/icons-material';

const QuizContentRenderer = ({ content, title, description }) => {
  const { questions, passing_score, time_limit, max_attempts } = content.content_details || {};
  const [answers, setAnswers] = useState({}); // Store user-selected answers
  const [submitted, setSubmitted] = useState(false); // Track submission status
  const [result, setResult] = useState(null); // Store quiz results
  const [showAnswers, setShowAnswers] = useState(false); // Toggle answer display

  const handleAnswerChange = (questionId, optionId) => {
    // Ensure optionId is treated as a string to match quiz data
    setAnswers((prev) => ({
      ...prev,
      [questionId]: String(optionId),
    }));
  };

  const handleSubmit = () => {
    console.log('Submitted answers:', answers); // Debug: Log user answers
    let earnedPoints = 0;
    const totalPoints = questions.reduce((sum, q) => {
      const points = q.points || 1; // Fallback to 1 if points is undefined
      console.log(`Question ${q.id} points: ${points}`); // Debug: Log points per question
      return sum + points;
    }, 0);
    const answerResults = {};

    questions.forEach((question) => {
      const selectedOptionId = answers[question.id];
      const correctOption = question.options.find((opt) => opt.is_correct);
      const isCorrect = selectedOptionId && String(selectedOptionId) === String(correctOption?.id);
      console.log(`Question ${question.id}: Selected ID=${selectedOptionId}, Correct ID=${correctOption?.id}, Is Correct=${isCorrect}`); // Debug: Log evaluation
      if (isCorrect) {
        earnedPoints += question.points || 1; // Use question.points with fallback
      }
      answerResults[question.id] = {
        selectedOptionId,
        correctOptionId: correctOption?.id,
        isCorrect,
      };
    });

    const scorePercentage = totalPoints > 0 ? (earnedPoints / totalPoints) * 100 : 0;
    const passed = scorePercentage >= passing_score;

    console.log(`Total Points: ${totalPoints}, Earned Points: ${earnedPoints}, Score: ${scorePercentage}%`); // Debug: Log results

    setResult({
      score: scorePercentage,
      passed,
      earnedPoints,
      totalPoints,
      answerResults,
    });
    setSubmitted(true);
  };

  const toggleShowAnswers = () => {
    setShowAnswers((prev) => !prev);
  };

  if (!questions || questions.length === 0) {
    return (
      <Paper elevation={1} sx={{ p: 3, mb: 2 }}>
        <Typography variant="h6" gutterBottom>
          {title}
        </Typography>
        <Typography color="text.secondary">No questions available for this quiz.</Typography>
      </Paper>
    );
  }

  return (
    <Paper elevation={1} sx={{ mb: 2 }}>
      {/* Header with metadata */}
      <Box sx={{ p: 2, borderBottom: 1, borderColor: 'divider' }}>
        <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
          <QuizIcon sx={{ mr: 1, color: 'primary.main' }} />
          <Typography variant="h6">{title}</Typography>
        </Box>
        {description && (
          <Typography variant="body2" color="text.secondary" gutterBottom>
            {description}
          </Typography>
        )}
        <Box sx={{ display: 'flex', gap: 2, mt: 1 }}>
          <Typography variant="caption" color="text.secondary">
            {questions.length} questions
          </Typography>
          <Typography variant="caption" color="text.secondary">
            Passing score: {passing_score}%
          </Typography>
          {time_limit && (
            <Typography variant="caption" color="text.secondary">
              Time limit: {time_limit} minutes
            </Typography>
          )}
          {max_attempts && (
            <Typography variant="caption" color="text.secondary">
              Max attempts: {max_attempts}
            </Typography>
          )}
        </Box>
      </Box>

      {/* Questions */}
      <Box sx={{ p: 3 }}>
        {questions.map((question, index) => (
          <Box key={question.id} sx={{ mb: 3 }}>
            <Typography variant="subtitle1" sx={{ fontWeight: 'bold', mb: 1 }}>
              {index + 1}. {question.text} ({question.points || 1} points)
            </Typography>
            {question.type === 'multiple_choice' && question.options.length > 0 ? (
              <RadioGroup
                value={answers[question.id] || ''}
                onChange={(e) => handleAnswerChange(question.id, e.target.value)}
                sx={{ ml: 2 }}
              >
                {question.options.map((option) => {
                  const isSelected = answers[question.id] === String(option.id);
                  const isCorrect = option.is_correct;
                  const showResult = submitted && showAnswers;
                  const optionStyle = showResult
                    ? {
                        color: isCorrect ? 'success.main' : isSelected && !isCorrect ? 'error.main' : 'text.primary',
                      }
                    : {};

                  return (
                    <FormControlLabel
                      key={option.id}
                      value={String(option.id)} // Ensure value is a string
                      control={<Radio disabled={submitted} />}
                      label={option.text}
                      sx={optionStyle}
                    />
                  );
                })}
              </RadioGroup>
            ) : (
              <Typography color="text.secondary">Question type "{question.type}" not supported.</Typography>
            )}
            {showAnswers && submitted && (
              <Typography
                variant="body2"
                sx={{
                  mt: 1,
                  color: result.answerResults[question.id].isCorrect ? 'success.main' : 'error.main',
                }}
              >
                {result.answerResults[question.id].isCorrect
                  ? 'Correct!'
                  : `Incorrect. Correct answer: ${
                      question.options.find((opt) => opt.id === result.answerResults[question.id].correctOptionId)?.text
                    }`}
              </Typography>
            )}
            {index < questions.length - 1 && <Divider sx={{ my: 2 }} />}
          </Box>
        ))}
        {result && (
          <Alert severity={result.passed ? 'success' : 'warning'} sx={{ mb: 2 }}>
            You scored {result.score.toFixed(1)}% ({result.earnedPoints}/{result.totalPoints} points).{' '}
            {result.passed ? 'You passed!' : 'You did not pass.'}
          </Alert>
        )}
        <Box sx={{ display: 'flex', gap: 2 }}>
          <Button
            variant="contained"
            color="primary"
            onClick={handleSubmit}
            disabled={submitted || Object.keys(answers).length < questions.length}
            sx={{ mt: 2 }}
          >
            {submitted ? 'Quiz Submitted' : 'Submit Quiz'}
          </Button>
          {submitted && (
            <Button variant="outlined" color="primary" onClick={toggleShowAnswers} sx={{ mt: 2 }}>
              {showAnswers ? 'Hide Answers' : 'Show Answers'}
            </Button>
          )}
        </Box>
      </Box>
    </Paper>
  );
};

export default QuizContentRenderer;
