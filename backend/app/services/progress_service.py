from typing import Dict, Any, List
from sqlalchemy.orm import Session
from app.models.user_answer import UserAnswer
from app.models.question import Question


class ProgressService:
    """学习进度服务类"""
    
    @classmethod
    def predict_exam_pass_rate(
        cls,
        db: Session,
        user_id: int,
        subject: str
    ) -> Dict[str, Any]:
        """预测考试通过率"""
        try:
            # 获取用户的答题记录
            user_answers = db.query(
                UserAnswer.question_id,
                UserAnswer.is_correct,
                Question.chapter,
                Question.difficulty
            ).join(
                Question, UserAnswer.question_id == Question.id
            ).filter(
                UserAnswer.user_id == user_id,
                Question.subject == subject
            ).all()
            
            if not user_answers:
                # 如果没有答题记录，返回默认预测
                return {
                    "pass_rate": 0,
                    "confidence": 0.5,
                    "recommendation": "建议开始练习，积累答题经验"
                }
            
            # 计算基础正确率
            total_answers = len(user_answers)
            correct_answers = sum(1 for _, is_correct, _, _ in user_answers if is_correct)
            base_correct_rate = correct_answers / total_answers
            
            # 按难度分组计算正确率
            difficulty_stats = {
                "easy": {"total": 0, "correct": 0},
                "medium": {"total": 0, "correct": 0},
                "hard": {"total": 0, "correct": 0}
            }
            
            for _, is_correct, _, difficulty in user_answers:
                if difficulty in difficulty_stats:
                    difficulty_stats[difficulty]["total"] += 1
                    if is_correct:
                        difficulty_stats[difficulty]["correct"] += 1
            
            # 计算加权正确率（难题权重更高）
            weighted_score = 0
            total_weight = 0
            
            for difficulty, stats in difficulty_stats.items():
                if stats["total"] > 0:
                    rate = stats["correct"] / stats["total"]
                    if difficulty == "easy":
                        weight = 1.0
                    elif difficulty == "medium":
                        weight = 1.5
                    else:  # hard
                        weight = 2.0
                    weighted_score += rate * weight
                    total_weight += weight
            
            weighted_correct_rate = weighted_score / total_weight if total_weight > 0 else 0
            
            # 预测通过率（基于加权正确率，加入一些启发式规则）
            if weighted_correct_rate < 0.6:
                pass_rate = min(30, int(weighted_correct_rate * 100))
            elif weighted_correct_rate < 0.75:
                pass_rate = min(60, int(weighted_correct_rate * 100))
            elif weighted_correct_rate < 0.85:
                pass_rate = min(80, int(weighted_correct_rate * 100))
            else:
                pass_rate = min(95, int(weighted_correct_rate * 100))
            
            # 计算置信度（基于答题数量）
            confidence = min(1.0, total_answers / 100)
            
            # 生成建议
            if pass_rate < 50:
                recommendation = "建议加强基础练习，重点关注薄弱章节"
            elif pass_rate < 70:
                recommendation = "继续保持练习，重点突破中等难度题目"
            else:
                recommendation = "状态良好，建议进行模拟考试，保持手感"
            
            return {
                "pass_rate": pass_rate,
                "confidence": round(confidence, 2),
                "base_correct_rate": round(base_correct_rate, 2),
                "weighted_correct_rate": round(weighted_correct_rate, 2),
                "difficulty_stats": difficulty_stats,
                "recommendation": recommendation
            }
            
        except Exception as e:
            print(f"预测考试通过率时出错: {str(e)}")
            # 返回默认数据
            return {
                "pass_rate": 0,
                "confidence": 0.5,
                "recommendation": "预测失败，请稍后重试"
            }
    
    @classmethod
    def get_learning_trend(
        cls,
        db: Session,
        user_id: int,
        subject: str
    ) -> Dict[str, Any]:
        """获取学习趋势"""
        try:
            # 获取用户的答题记录（按时间排序）
            user_answers = db.query(
                UserAnswer.created_at,
                UserAnswer.is_correct
            ).join(
                Question, UserAnswer.question_id == Question.id
            ).filter(
                UserAnswer.user_id == user_id,
                Question.subject == subject
            ).order_by(
                UserAnswer.created_at
            ).all()
            
            if not user_answers:
                return {
                    "trend_data": [],
                    "improvement": 0,
                    "recommendation": "暂无学习记录"
                }
            
            # 按天分组计算正确率
            daily_stats = {}
            for created_at, is_correct in user_answers:
                date_str = created_at.strftime("%Y-%m-%d")
                if date_str not in daily_stats:
                    daily_stats[date_str] = {"total": 0, "correct": 0}
                daily_stats[date_str]["total"] += 1
                if is_correct:
                    daily_stats[date_str]["correct"] += 1
            
            # 转换为趋势数据
            trend_data = []
            for date_str, stats in sorted(daily_stats.items()):
                if stats["total"] > 0:
                    correct_rate = stats["correct"] / stats["total"]
                    trend_data.append({
                        "date": date_str,
                        "correct_rate": round(correct_rate, 2),
                        "total_questions": stats["total"]
                    })
            
            # 计算改进趋势
            improvement = 0
            if len(trend_data) >= 2:
                first_rate = trend_data[0]["correct_rate"]
                last_rate = trend_data[-1]["correct_rate"]
                improvement = round((last_rate - first_rate) * 100, 2)
            
            # 生成建议
            if improvement > 10:
                recommendation = "学习进步明显，继续保持良好的学习状态"
            elif improvement > 0:
                recommendation = "学习有一定进步，建议增加练习强度"
            elif improvement > -10:
                recommendation = "学习状态稳定，建议针对薄弱环节加强练习"
            else:
                recommendation = "学习状态有所下降，建议调整学习方法"
            
            return {
                "trend_data": trend_data,
                "improvement": improvement,
                "recommendation": recommendation
            }
            
        except Exception as e:
            print(f"获取学习趋势时出错: {str(e)}")
            # 返回默认数据
            return {
                "trend_data": [],
                "improvement": 0,
                "recommendation": "获取趋势失败，请稍后重试"
            }
