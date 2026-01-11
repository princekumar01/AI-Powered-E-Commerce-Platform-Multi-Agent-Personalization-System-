import { Star, BarChart3 } from 'lucide-react';
import { Review } from '../types/product';
import { useState } from 'react';
import { analyzeFeedback } from '../services/api';

interface FeedbackSectionProps {
  reviews: Review[];
  productName: string;
  productId: string;
  onSubmitReview?: (rating: number, comment: string) => void;
  isLoggedIn?: boolean;
}

export function FeedbackSection({ reviews, productName, productId, onSubmitReview, isLoggedIn = false }: FeedbackSectionProps) {
  const [showReviewForm, setShowReviewForm] = useState(false);
  const [rating, setRating] = useState(0);
  const [hoveredRating, setHoveredRating] = useState(0);
  const [comment, setComment] = useState('');
  const [analysisData, setAnalysisData] = useState<any>(null);
  const [showAnalysis, setShowAnalysis] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);

  const averageRating = reviews.length > 0 
    ? reviews.reduce((sum, review) => sum + review.rating, 0) / reviews.length 
    : 0;

  const renderStars = (rating: number) => {
    return (
      <div className="flex gap-1">
        {[1, 2, 3, 4, 5].map((star) => (
          <Star
            key={star}
            className={`w-4 h-4 ${
              star <= rating
                ? 'fill-yellow-400 text-yellow-400'
                : 'fill-gray-200 text-gray-200'
            }`}
          />
        ))}
      </div>
    );
  };

  const handleSubmitReview = (e: React.FormEvent) => {
    e.preventDefault();
    if (rating > 0 && comment.trim() && onSubmitReview) {
      onSubmitReview(rating, comment);
      setRating(0);
      setComment('');
      setShowReviewForm(false);
    }
  };

  const handleAnalyzeReviews = async () => {
    setIsAnalyzing(true);
    const analysis = await analyzeFeedback(productId);
    if (analysis) {
      setAnalysisData(analysis);
      setShowAnalysis(true);
    } else {
      alert('Failed to analyze reviews. Please try again.');
    }
    setIsAnalyzing(false);
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6 mt-8">
      <div className="mb-6">
        <div className="flex items-center justify-between mb-4">
          <h2>Customer Reviews</h2>
          <div className="flex gap-3">
            {reviews.length > 0 && (
              <button
                onClick={handleAnalyzeReviews}
                disabled={isAnalyzing}
                className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors flex items-center gap-2 disabled:bg-gray-400"
              >
                <BarChart3 className="w-4 h-4" />
                {isAnalyzing ? 'Analyzing...' : 'Analyze Reviews'}
              </button>
            )}
            {isLoggedIn && onSubmitReview && (
              <button
                onClick={() => setShowReviewForm(!showReviewForm)}
                className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
              >
                {showReviewForm ? 'Cancel' : 'Write a Review'}
              </button>
            )}
          </div>
        </div>
        {reviews.length > 0 && (
          <div className="flex items-center gap-3">
            <div className="flex items-center gap-2">
              <Star className="w-6 h-6 fill-yellow-400 text-yellow-400" />
              <span className="text-xl">{averageRating.toFixed(1)}</span>
            </div>
            <span className="text-gray-600">Based on {reviews.length} reviews</span>
          </div>
        )}
      </div>

      {/* Analysis Results */}
      {showAnalysis && analysisData && (
        <div className="mb-6 p-4 bg-blue-50 rounded-lg border border-blue-200">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-lg font-semibold text-blue-800">Review Analysis</h3>
            <button
              onClick={() => setShowAnalysis(false)}
              className="text-blue-600 hover:text-blue-800 text-xl font-bold"
            >
              ×
            </button>
          </div>
          {analysisData.report && (
            <div className="bg-white rounded-lg border p-4">
              {/* Process the report before rendering */}
              {(() => {
                // Pre-process the report to remove quotes from highlight lines and dashed lines
                const lines = analysisData.report.split('\n');
                // Filter out the dashed lines and process the remaining lines
                const processedLines = lines
                  .filter((line: string) => !line.includes('-----')) // Remove dashed lines
                  .map((line: string) => {
                    if (line.trim().startsWith('-')) {
                      // Remove quotes from the entire line
                      return line.replace(/"/g, '');
                    }
                    return line;
                  });
                
                // Now render the processed lines
                return processedLines.map((line: string, index: number) => {
                  if (line.trim() === '') return <br key={index} />;
                  if (line.includes('Product Name:')) {
                    return <h4 key={index} className="text-lg font-bold text-gray-800 mb-2">{line.replace('Product Name:', '').trim()}</h4>;
                  }
                  if (line.includes('Average Rating:')) {
                    return <p key={index} className="text-sm font-semibold text-green-600 mb-2">{line}</p>;
                  }
                  if (line.includes('Summary:')) {
                    return <p key={index} className="text-sm font-semibold text-blue-700 mb-2">{line}</p>;
                  }
                  if (line.includes('Highlights:')) {
                    return <p key={index} className="text-sm font-semibold text-purple-700 mb-2">{line}</p>;
                  }
                  if (line.trim().startsWith('-')) {
                    // Clean the text (quotes already removed in pre-processing)
                    const cleanedText = line
                      .replace(/^-\s*/, '')                // Remove dash and space at the beginning
                      .replace(/&quot;/g, '')              // Remove HTML quote entities
                      .trim();                             // Trim any extra whitespace
                    
                    return (
                      <div key={index} className="ml-4 mb-2">
                        <p className="text-sm text-gray-700 italic bg-gray-50 p-2 rounded border-l-4 border-blue-300">
                          {cleanedText}
                        </p>
                      </div>
                    );
                  }
                  // Removed the condition for dashed lines since we filtered them out
                  return <p key={index} className="text-sm text-gray-700 mb-1">{line}</p>;
                });
              })()}
            </div>
          )}
        </div>
      )}

      {/* Review Form */}
      {showReviewForm && isLoggedIn && onSubmitReview && (
        <form onSubmit={handleSubmitReview} className="mb-6 p-4 bg-gray-50 rounded-lg">
          <h3 className="mb-4">Share your experience</h3>
          
          {/* Star Rating Input */}
          <div className="mb-4">
            <label className="block text-sm mb-2 text-gray-700">Your Rating</label>
            <div className="flex gap-2">
              {[1, 2, 3, 4, 5].map((star) => (
                <button
                  key={star}
                  type="button"
                  onClick={() => setRating(star)}
                  onMouseEnter={() => setHoveredRating(star)}
                  onMouseLeave={() => setHoveredRating(0)}
                  className="transition-transform hover:scale-110"
                >
                  <Star
                    className={`w-8 h-8 ${
                      star <= (hoveredRating || rating)
                        ? 'fill-yellow-400 text-yellow-400'
                        : 'fill-gray-200 text-gray-200'
                    }`}
                  />
                </button>
              ))}
            </div>
          </div>

          {/* Comment Input */}
          <div className="mb-4">
            <label htmlFor="comment" className="block text-sm mb-2 text-gray-700">
              Your Review
            </label>
            <textarea
              id="comment"
              value={comment}
              onChange={(e) => setComment(e.target.value)}
              required
              rows={4}
              placeholder="Share your thoughts about this product..."
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
            />
          </div>

          <div className="flex gap-3">
            <button
              type="submit"
              disabled={rating === 0 || comment.trim() === ''}
              className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:bg-gray-300 disabled:cursor-not-allowed"
            >
              Submit Review
            </button>
            <button
              type="button"
              onClick={() => {
                setShowReviewForm(false);
                setRating(0);
                setComment('');
              }}
              className="px-6 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
            >
              Cancel
            </button>
          </div>
        </form>
      )}

      {/* Reviews List */}
      {reviews.length === 0 && !showReviewForm ? (
        <p className="text-center text-gray-500 py-8">No reviews yet. Be the first to review!</p>
      ) : (
        <div className="space-y-4">
          {reviews.map((review) => (
            <div key={review.id} className="border-b border-gray-200 pb-4 last:border-0">
              <div className="flex items-start justify-between mb-2">
                <div>
                  <p className="mb-1">{review.userName}</p>
                  {renderStars(review.rating)}
                </div>
                <p className="text-sm text-gray-500">{review.date}</p>
              </div>
              <p className="text-gray-600">{review.comment}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
