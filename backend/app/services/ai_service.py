import os
import requests
import json
import traceback
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.user_answer import UserAnswer
from app.models.question import Question
from app.core.redis import redis_client
from app.core.config import settings


class AIService:
    """AI服务类"""
    
    # DeepSeek API 配置
    DEEPSEEK_API_KEY = settings.DEEPSEEK_API_KEY
    DEEPSEEK_API_URL = settings.DEEPSEEK_API_URL
    DEEPSEEK_MODEL = settings.DEEPSEEK_MODEL
    
    @classmethod
    def analyze_user_weaknesses(
        cls,
        db: Session,
        user_id: int,
        subject: str
    ) -> Dict[str, Any]:
        """分析用户薄弱点"""
        try:
            # 尝试从缓存获取
            cache_key = f"weakness_analysis:{user_id}:{subject}"
            cached_result = redis_client.get(cache_key)
            if cached_result:
                print(f"从缓存获取分析结果，用户ID: {user_id}, 科目: {subject}")
                return cached_result
            
            print(f"开始分析用户薄弱点，用户ID: {user_id}, 科目: {subject}")
            
            # 统计各章节的正确率
            # 直接查询所有相关数据，然后在Python代码中进行计算
            user_answers = db.query(
                UserAnswer.question_id,
                UserAnswer.is_correct,
                Question.chapter
            ).join(
                Question, UserAnswer.question_id == Question.id
            ).filter(
                UserAnswer.user_id == user_id,
                Question.subject == subject
            ).all()
            
            # 按章节分组计算
            chapter_stats_dict = {}
            for question_id, is_correct, chapter in user_answers:
                if chapter not in chapter_stats_dict:
                    chapter_stats_dict[chapter] = {'total': 0, 'correct': 0}
                chapter_stats_dict[chapter]['total'] += 1
                if is_correct:
                    chapter_stats_dict[chapter]['correct'] += 1
            
            # 转换为与之前相同的格式
            chapter_stats = []
            for chapter, stats in chapter_stats_dict.items():
                chapter_stats.append((chapter, stats['total'], stats['correct']))
            
            print(f"查询结果: {chapter_stats}")
            
            chapter_analysis = []
            weak_chapters = []
            
            if not chapter_stats:
                # 如果没有答题记录，返回默认数据
                subject_name = "科目一" if subject == "subject1" else "科目四"
                ai_report = f"{subject_name}学习分析报告\n\n暂无答题记录，建议开始练习。"
                recommended_focus = ["开始基础练习", "熟悉考试题型", "逐步提高难度"]
                result = {
                    "weak_chapters": weak_chapters,
                    "chapter_analysis": chapter_analysis,
                    "ai_report": ai_report,
                    "recommended_focus": recommended_focus
                }
                # 缓存结果
                redis_client.set(cache_key, result, expire=3600)
                return result
            
            for chapter, total, correct in chapter_stats:
                if total > 0:
                    correct_rate = (correct / total) * 100
                    chapter_analysis.append({
                        "chapter": chapter,
                        "correct_rate": round(correct_rate, 2),
                        "total_questions": total,
                        "correct_questions": correct
                    })
                    
                    # 正确率低于60%的章节视为薄弱章节
                    if correct_rate < 60:
                        weak_chapters.append(chapter)
            
            # 调用DeepSeek API生成分析报告
            ai_report = cls._generate_ai_report(chapter_analysis, weak_chapters, subject)
            
            # 生成推荐学习重点
            recommended_focus = cls._generate_recommended_focus(weak_chapters, subject)
            
            result = {
                "weak_chapters": weak_chapters,
                "chapter_analysis": chapter_analysis,
                "ai_report": ai_report,
                "recommended_focus": recommended_focus
            }
            
            # 缓存结果
            redis_client.set(cache_key, result, expire=3600)
            
            return result
        except Exception as e:
            print(f"分析用户薄弱点时出错: {str(e)}")
            print(traceback.format_exc())
            # 返回默认数据
            return {
                "weak_chapters": [],
                "chapter_analysis": [],
                "ai_report": f"分析失败: {str(e)}",
                "recommended_focus": ["请稍后重试"]
            }
    
    @classmethod
    def recommend_questions(
        cls,
        db: Session,
        user_id: int,
        subject: str,
        weak_chapters: List[str],
        question_count: int = 10
    ) -> Dict[str, Any]:
        """智能推荐题目"""
        try:
            # 尝试从缓存获取
            cache_key = f"recommended_questions:{user_id}:{subject}:{':'.join(sorted(weak_chapters))}:{question_count}"
            cached_result = redis_client.get(cache_key)
            if cached_result:
                print(f"从缓存获取推荐题目，用户ID: {user_id}, 科目: {subject}")
                return cached_result
            
            # 构建查询
            query = db.query(Question).filter(
                Question.subject == subject
            )
            
            # 如果指定了薄弱章节，优先从这些章节中推荐
            if weak_chapters:
                query = query.filter(Question.chapter.in_(weak_chapters))
            
            # 按难度和练习次数排序，优先推荐中等难度且练习次数较少的题目
            questions = query.order_by(
                Question.difficulty,
                Question.practice_count
            ).limit(question_count).all()
            
            recommended_questions = []
            for question in questions:
                recommended_questions.append({
                    "question_id": question.id,
                    "content": question.content,
                    "question_type": question.question_type,
                    "chapter": question.chapter,
                    "difficulty": question.difficulty
                })
            
            result = {
                "questions": recommended_questions,
                "recommended_chapters": weak_chapters
            }
            
            # 缓存结果
            redis_client.set(cache_key, result, expire=1800)
            
            return result
        except Exception as e:
            print(f"推荐题目时出错: {str(e)}")
            print(traceback.format_exc())
            # 返回默认数据
            return {
                "questions": [],
                "recommended_chapters": weak_chapters
            }
    
    @classmethod
    def _call_deepseek_api(cls, prompt: str) -> str:
        """调用DeepSeek API"""
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {cls.DEEPSEEK_API_KEY}"
        }
        
        data = {
            "model": cls.DEEPSEEK_MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.7,
            "max_tokens": 1000
        }
        
        try:
            response = requests.post(
                f"{cls.DEEPSEEK_API_URL}/chat/completions",
                headers=headers,
                json=data,
                timeout=30
            )
            response.raise_for_status()
            result = response.json()
            return result["choices"][0]["message"]["content"]
        except Exception as e:
            # 如果API调用失败，返回模拟数据
            print(f"调用DeepSeek API失败: {str(e)}")
            return "这是一个模拟的AI解析。在实际环境中，这里会调用DeepSeek API生成真实的解析内容。"
    
    @classmethod
    def _generate_ai_report(
        cls,
        chapter_analysis: List[Dict[str, Any]],
        weak_chapters: List[str],
        subject: str
    ) -> str:
        """生成AI分析报告"""
        subject_name = "科目一" if subject == "subject1" else "科目四"
        
        report = f"{subject_name}学习分析报告\n\n"
        report += "====================================\n"
        report += "章节正确率分析：\n"
        
        for chapter_data in chapter_analysis:
            report += f"- {chapter_data['chapter']}: {chapter_data['correct_rate']}% ({chapter_data['correct_questions']}/{chapter_data['total_questions']})\n"
        
        report += "\n薄弱章节：\n"
        if weak_chapters:
            for chapter in weak_chapters:
                report += f"- {chapter}\n"
        else:
            report += "- 暂无明显薄弱章节\n"
        
        report += "\n学习建议：\n"
        report += "1. 针对薄弱章节进行重点复习\n"
        report += "2. 多做相关章节的练习题\n"
        report += "3. 定期回顾错题，加深记忆\n"
        
        return report
    
    @classmethod
    def _generate_recommended_focus(
        cls,
        weak_chapters: List[str],
        subject: str
    ) -> List[str]:
        """生成推荐学习重点"""
        recommendations = []
        
        if weak_chapters:
            for chapter in weak_chapters:
                recommendations.append(f"重点复习 {chapter}")
                recommendations.append(f"多做 {chapter} 相关的练习题")
        else:
            recommendations.append("保持当前学习状态")
            recommendations.append("定期进行模拟考试")
            recommendations.append("回顾错题，巩固知识点")
        
        return recommendations
    
    @classmethod
    def chat_with_assistant(
        cls,
        db: Session,
        user_id: int,
        message: str,
        session_id: str,
        history: List[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """与AI助手聊天"""
        try:
            # 构建系统提示词
            system_prompt = """你是一位专业的驾照考试学习助手，可以帮助用户解答关于科目一和科目四考试的各种问题。

你的职责包括：
1. 解答交通法规、安全驾驶知识等问题
2. 帮助用户理解题目解析
3. 提供学习建议和备考策略
4. 回答关于考试流程、注意事项等问题

重要要求：
- 请用友好、专业的语气回答用户的问题
- 回答要简洁明了，易于理解
- 直接输出纯文本，不要包含任何Markdown格式（如**加粗**、*斜体*、#标题、-列表等）
- 不要使用任何特殊符号或格式标记
- 使用自然语言段落或简单数字编号即可"""
            
            # 构建消息列表
            messages = [
                {"role": "system", "content": system_prompt}
            ]
            
            # 添加历史消息
            if history:
                for msg in history:
                    messages.append({"role": msg["role"], "content": msg["content"]})
            
            # 添加当前用户消息
            messages.append({"role": "user", "content": message})
            
            # 调用DeepSeek API
            response = cls._call_deepseek_api_chat(messages)
            
            return {
                "response": response,
                "session_id": session_id
            }
        except Exception as e:
            print(f"聊天时出错: {str(e)}")
            print(traceback.format_exc())
            return {
                "response": "抱歉，我暂时无法回答您的问题，请稍后重试。",
                "session_id": session_id
            }
    
    @classmethod
    def _call_deepseek_api_chat(cls, messages: List[Dict[str, str]]) -> str:
        """调用DeepSeek API进行聊天"""
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {cls.DEEPSEEK_API_KEY}"
        }
        
        data = {
            "model": cls.DEEPSEEK_MODEL,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 2000
        }
        
        try:
            response = requests.post(
                f"{cls.DEEPSEEK_API_URL}/chat/completions",
                headers=headers,
                json=data,
                timeout=30
            )
            response.raise_for_status()
            result = response.json()
            return result["choices"][0]["message"]["content"]
        except Exception as e:
            print(f"调用DeepSeek API失败: {str(e)}")
            # 如果API调用失败，返回默认回复
            return "抱歉，我暂时无法连接到AI服务，请稍后重试。"
    
    @classmethod
    def analyze_question(
        cls,
        db: Session,
        question_id: int,
        user_id: int
    ) -> Dict[str, str]:
        """AI解析题目"""
        try:
            # 尝试从缓存获取
            cache_key = f"question_analysis:{question_id}"
            cached_result = redis_client.get(cache_key)
            if cached_result:
                return cached_result
            
            # 获取题目信息
            question = db.query(Question).filter(Question.id == question_id).first()
            if not question:
                return {"analysis": "题目不存在"}
            
            # 构建提示词
            system_prompt = """你是一位专业的驾照考试题目解析专家，擅长解析科目一和科目四的题目。

请根据以下题目信息，生成详细的解析：
1. 解析要清晰易懂，帮助用户理解题目考点
2. 解释正确答案的原因
3. 分析错误选项的问题所在
4. 提供相关的交通法规知识点
5. 直接输出纯文本，不要包含任何Markdown格式（如**加粗**、*斜体*、#标题、-列表等）
6. 不要使用任何特殊符号或格式标记
7. 使用自然语言段落或简单数字编号即可"""
            
            # 构建题目内容
            question_content = f"题目内容：{question.content}\n\n"
            
            # 添加选项
            if question.options:
                question_content += "选项：\n"
                for key, value in question.options.items():
                    question_content += f"{key}. {value}\n"
            
            # 添加正确答案
            question_content += f"\n正确答案：{question.correct_answer}\n"
            
            # 构建消息列表
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question_content}
            ]
            
            # 调用DeepSeek API
            analysis = cls._call_deepseek_api_chat(messages)
            
            # 缓存结果
            result = {"analysis": analysis}
            redis_client.set(cache_key, result, expire=3600)
            
            return result
        except Exception as e:
            print(f"解析题目时出错: {str(e)}")
            print(traceback.format_exc())
            # 返回默认数据
            return {"analysis": f"解析失败: {str(e)}"}
