from typing import List, Tuple, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc
from app.models.forum import ForumCategory, ForumPost, ForumComment, ForumLike, UserReadPost, UserFollow
from app.schemas.forum import ForumPostCreate, ForumPostUpdate, ForumCommentCreate
import json
import math


class ForumService:
    """论坛服务类"""

    @classmethod
    def get_categories(cls, db: Session) -> List[ForumCategory]:
        """获取所有板块"""
        return db.query(ForumCategory).order_by(ForumCategory.sort_order).all()

    @classmethod
    def create_category(cls, db: Session, name: str, description: Optional[str] = None) -> ForumCategory:
        """创建板块"""
        category = ForumCategory(
            name=name,
            description=description
        )
        db.add(category)
        db.commit()
        db.refresh(category)
        return category

    @classmethod
    def get_posts(cls, db: Session, category_id: Optional[int] = None, search: Optional[str] = None, page: int = 1, page_size: int = 10, user_id: Optional[int] = None) -> Tuple[List[ForumPost], int]:
        """获取帖子列表"""
        query = db.query(ForumPost)

        if category_id:
            query = query.filter(ForumPost.category_id == category_id)
        
        if search:
            search_pattern = f"%{search}%"
            query = query.filter(
                (ForumPost.title.like(search_pattern)) | 
                (ForumPost.content.like(search_pattern))
            )

        total = query.count()
        posts = query.order_by(desc(ForumPost.created_at)).offset((page - 1) * page_size).limit(page_size).all()

        # 如果提供了用户ID，查询已读状态
        if user_id:
            # 获取该用户已读的帖子ID列表
            read_post_ids = db.query(UserReadPost).filter(UserReadPost.user_id == user_id).all()
            read_post_id_set = {rp.post_id for rp in read_post_ids}
            
            # 为每个帖子添加已读状态
            for post in posts:
                post.is_read = post.id in read_post_id_set

        return posts, total

    @classmethod
    def get_post_by_id(cls, db: Session, post_id: int, user_id: Optional[int] = None) -> Optional[ForumPost]:
        """根据ID获取帖子"""
        post = db.query(ForumPost).filter(
            ForumPost.id == post_id
        ).first()

        # 增加浏览量
        if post:
            post.view_count += 1
            db.commit()

        # 如果提供了用户ID，查询已读状态
        if user_id and post:
            read_post = db.query(UserReadPost).filter(
                UserReadPost.user_id == user_id,
                UserReadPost.post_id == post_id
            ).first()
            post.is_read = read_post is not None

        return post

    @classmethod
    def create_post(cls, db: Session, user_id: int, post_data: ForumPostCreate) -> ForumPost:
        """创建帖子"""
        # 处理图片列表：只有当images不为空列表时才转换为JSON
        images_json = json.dumps(post_data.images) if post_data.images and len(post_data.images) > 0 else None
        
        # 处理内容块
        content_blocks_json = None
        if post_data.content_blocks and len(post_data.content_blocks) > 0:
            # 将Pydantic模型转换为字典，按order排序
            blocks_dict = [block.model_dump() for block in post_data.content_blocks]
            sorted_blocks = sorted(blocks_dict, key=lambda x: x['order'])
            content_blocks_json = json.dumps(sorted_blocks)
        
        post = ForumPost(
            user_id=user_id,
            title=post_data.title,
            content=post_data.content,
            images=images_json,
            content_blocks=content_blocks_json,
            category_id=post_data.category_id
        )
        db.add(post)
        db.commit()
        db.refresh(post)
        return post

    @classmethod
    def update_post(cls, db: Session, post_id: int, user_id: int, post_data: ForumPostUpdate) -> Optional[ForumPost]:
        """更新帖子"""
        post = db.query(ForumPost).filter(
            ForumPost.id == post_id,
            ForumPost.user_id == user_id
        ).first()

        if not post:
            return None

        # 更新字段
        update_data = post_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            if field == "images":
                # 处理图片列表
                setattr(post, field, json.dumps(value) if value else None)
            elif field == "content_blocks":
                # 处理内容块：将Pydantic模型转换为字典，按order排序后存储
                if value and len(value) > 0:
                    # 如果值已经是字典列表（通过API传入），直接使用；如果是模型对象，转换为字典
                    if hasattr(value[0], 'model_dump'):
                        blocks_dict = [block.model_dump() for block in value]
                    else:
                        blocks_dict = value
                    sorted_blocks = sorted(blocks_dict, key=lambda x: x.get('order', 0))
                    setattr(post, field, json.dumps(sorted_blocks))
                else:
                    setattr(post, field, None)
            else:
                setattr(post, field, value)

        db.commit()
        db.refresh(post)
        return post

    @classmethod
    def delete_post(cls, db: Session, post_id: int, user_id: int) -> bool:
        """删除帖子（物理删除）"""
        post = db.query(ForumPost).filter(
            ForumPost.id == post_id,
            ForumPost.user_id == user_id
        ).first()

        if not post:
            return False

        # 收集所有要删除的评论ID
        comments = db.query(ForumComment).filter(
            ForumComment.post_id == post_id
        ).all()
        
        comment_ids = [comment.id for comment in comments]
        
        # 删除帖子的点赞记录
        db.query(ForumLike).filter(
            ForumLike.target_type == "post",
            ForumLike.target_id == post_id
        ).delete()
        
        # 删除评论的点赞记录
        if comment_ids:
            db.query(ForumLike).filter(
                ForumLike.target_type == "comment",
                ForumLike.target_id.in_(comment_ids)
            ).delete()
        
        # 物理删除帖子（级联删除会自动删除评论和已读记录）
        db.delete(post)
        db.commit()
        return True

    @classmethod
    def get_comments(cls, db: Session, post_id: int) -> List[ForumComment]:
        """获取帖子的评论列表（树形结构）"""
        # 先获取所有评论
        comments = db.query(ForumComment).filter(
            ForumComment.post_id == post_id
        ).order_by(ForumComment.created_at).all()

        # 构建评论树
        comment_map = {comment.id: comment for comment in comments}
        root_comments = []

        for comment in comments:
            if comment.parent_id is None:
                # 根评论 - 初始化空的replies列表
                comment.replies = []
                root_comments.append(comment)

        for comment in comments:
            if comment.parent_id is not None:
                # 回复评论，添加到父评论的replies中
                if comment.parent_id in comment_map:
                    parent = comment_map[comment.parent_id]
                    if not hasattr(parent, 'replies') or parent.replies is None:
                        parent.replies = []
                    parent.replies.append(comment)

        return root_comments

    @classmethod
    def create_comment(cls, db: Session, user_id: int, post_id: int, comment_data: ForumCommentCreate) -> ForumComment:
        """创建评论"""
        # 处理图片列表：只有当images不为空列表时才转换为JSON
        images_json = json.dumps(comment_data.images) if comment_data.images and len(comment_data.images) > 0 else None
        
        comment = ForumComment(
            user_id=user_id,
            post_id=post_id,
            content=comment_data.content,
            images=images_json,
            parent_id=comment_data.parent_id
        )
        db.add(comment)

        # 更新帖子的回复数
        post = db.query(ForumPost).filter(ForumPost.id == post_id).first()
        if post:
            post.reply_count += 1
            
            # 如果评论者不是帖子作者，发送评论通知
            if post.user_id != user_id:
                from app.models.user import User
                commenter = db.query(User).filter(User.id == user_id).first()
                if commenter:
                    from app.services.notification_service import NotificationService
                    NotificationService.create_comment_notification(
                        db, post.user_id, post_id, post.title, commenter.username
                    )
            
            # 如果是回复评论，发送回复通知
            if comment_data.parent_id:
                parent_comment = db.query(ForumComment).filter(
                    ForumComment.id == comment_data.parent_id
                ).first()
                if parent_comment and parent_comment.user_id != user_id and parent_comment.user_id != post.user_id:
                    from app.models.user import User
                    replier = db.query(User).filter(User.id == user_id).first()
                    if replier:
                        from app.services.notification_service import NotificationService
                        NotificationService.create_reply_notification(
                            db, parent_comment.user_id, comment_data.parent_id, post.title, replier.username
                        )

        db.commit()
        db.refresh(comment)
        return comment

    @classmethod
    def delete_comment(cls, db: Session, comment_id: int, user_id: int) -> bool:
        """删除评论（物理删除）"""
        comment = db.query(ForumComment).filter(
            ForumComment.id == comment_id,
            ForumComment.user_id == user_id
        ).first()

        if not comment:
            return False

        # 查找所有子评论（回复）
        child_comments = db.query(ForumComment).filter(
            ForumComment.parent_id == comment_id
        ).all()

        # 收集所有要删除的评论ID
        delete_comment_ids = [comment.id] + [child.id for child in child_comments]

        # 删除评论的点赞记录
        db.query(ForumLike).filter(
            ForumLike.target_type == "comment",
            ForumLike.target_id.in_(delete_comment_ids)
        ).delete()

        # 更新帖子的回复数
        post = db.query(ForumPost).filter(ForumPost.id == comment.post_id).first()
        if post:
            delete_count = len(delete_comment_ids)
            if post.reply_count >= delete_count:
                post.reply_count -= delete_count
            else:
                post.reply_count = 0

        # 物理删除评论及其子评论
        for child in child_comments:
            db.delete(child)
        db.delete(comment)

        db.commit()
        return True

    @classmethod
    def toggle_like(cls, db: Session, user_id: int, target_type: str, target_id: int) -> Tuple[bool, int]:
        """切换点赞状态"""
        # 查找是否已点赞
        like = db.query(ForumLike).filter(
            ForumLike.user_id == user_id,
            ForumLike.target_type == target_type,
            ForumLike.target_id == target_id
        ).first()

        if like:
            # 已点赞，取消点赞
            db.delete(like)
            liked = False
        else:
            # 未点赞，添加点赞
            like = ForumLike(
                user_id=user_id,
                target_type=target_type,
                target_id=target_id
            )
            db.add(like)
            liked = True

        # 更新点赞数
        if target_type == "post":
            target = db.query(ForumPost).filter(ForumPost.id == target_id).first()
        else:
            target = db.query(ForumComment).filter(ForumComment.id == target_id).first()

        if target:
            if liked:
                target.like_count += 1
                
                # 如果是点赞帖子且点赞者不是帖子作者，发送通知
                if target_type == "post" and hasattr(target, 'user_id') and target.user_id != user_id:
                    from app.models.user import User
                    liker = db.query(User).filter(User.id == user_id).first()
                    if liker:
                        from app.services.notification_service import NotificationService
                        NotificationService.create_like_notification(
                            db, target.user_id, target_id, target.title, liker.username
                        )
            else:
                if target.like_count > 0:
                    target.like_count -= 1

        db.commit()

        # 返回最新的点赞数
        like_count = target.like_count if target else 0
        return liked, like_count

    @classmethod
    def mark_post_as_read(cls, db: Session, user_id: int, post_id: int) -> bool:
        """标记帖子为已读"""
        # 检查是否已读
        existing_read = db.query(UserReadPost).filter(
            UserReadPost.user_id == user_id,
            UserReadPost.post_id == post_id
        ).first()

        if existing_read:
            # 已读，无需重复标记
            return False

        # 创建已读记录
        read_post = UserReadPost(
            user_id=user_id,
            post_id=post_id
        )
        db.add(read_post)
        db.commit()
        return True

    @classmethod
    def toggle_follow(cls, db: Session, follower_id: int, following_id: int) -> bool:
        """切换关注状态"""
        # 查找是否已关注
        follow = db.query(UserFollow).filter(
            UserFollow.follower_id == follower_id,
            UserFollow.following_id == following_id
        ).first()

        if follow:
            # 已关注，取消关注
            db.delete(follow)
            following = False
        else:
            # 未关注，添加关注
            follow = UserFollow(
                follower_id=follower_id,
                following_id=following_id
            )
            db.add(follow)
            following = True
            
            # 发送关注通知
            from app.models.user import User
            follower = db.query(User).filter(User.id == follower_id).first()
            if follower:
                from app.services.notification_service import NotificationService
                NotificationService.create_follow_notification(
                    db, following_id, follower.username
                )

        db.commit()
        return following

    @classmethod
    def get_following_users(cls, db: Session, user_id: int) -> List:
        """获取用户关注列表"""
        follows = db.query(UserFollow).filter(
            UserFollow.follower_id == user_id
        ).all()
        
        # 获取被关注的用户信息
        from app.models.user import User
        following_ids = [f.following_id for f in follows]
        users = db.query(User).filter(User.id.in_(following_ids)).all()
        
        return users

    @classmethod
    def get_follower_users(cls, db: Session, user_id: int) -> List:
        """获取用户粉丝列表"""
        follows = db.query(UserFollow).filter(
            UserFollow.following_id == user_id
        ).all()
        
        # 获取关注者的用户信息
        from app.models.user import User
        follower_ids = [f.follower_id for f in follows]
        users = db.query(User).filter(User.id.in_(follower_ids)).all()
        
        return users

    @classmethod
    def get_following_posts(cls, db: Session, user_id: int, page: int = 1, page_size: int = 10) -> Tuple[List[ForumPost], int]:
        """获取关注用户的帖子列表"""
        # 获取关注的用户ID列表
        follows = db.query(UserFollow).filter(
            UserFollow.follower_id == user_id
        ).all()
        
        if not follows:
            return [], 0
        
        following_ids = [f.following_id for f in follows]
        
        # 查询关注用户的帖子
        query = db.query(ForumPost).filter(
            ForumPost.user_id.in_(following_ids)
        )
        
        total = query.count()
        posts = query.order_by(desc(ForumPost.created_at)).offset((page - 1) * page_size).limit(page_size).all()

        # 查询已读状态
        read_post_ids = db.query(UserReadPost).filter(UserReadPost.user_id == user_id).all()
        read_post_id_set = {rp.post_id for rp in read_post_ids}
        
        # 为每个帖子添加已读状态
        for post in posts:
            post.is_read = post.id in read_post_id_set

        return posts, total

    @classmethod
    def get_user_posts(cls, db: Session, user_id: int, search: Optional[str] = None, page: int = 1, page_size: int = 10) -> Tuple[List[ForumPost], int]:
        """获取用户的帖子"""
        query = db.query(ForumPost).filter(
            ForumPost.user_id == user_id
        )
        
        if search:
            search_pattern = f"%{search}%"
            query = query.filter(
                (ForumPost.title.like(search_pattern)) | 
                (ForumPost.content.like(search_pattern))
            )

        total = query.count()
        posts = query.order_by(desc(ForumPost.created_at)).offset((page - 1) * page_size).limit(page_size).all()

        # 所有帖子都标记为已读
        for post in posts:
            post.is_read = True

        return posts, total

    @classmethod
    def get_user_comments(cls, db: Session, user_id: int, search: Optional[str] = None, page: int = 1, page_size: int = 10) -> Tuple[List[ForumComment], int]:
        """获取用户的评论"""
        query = db.query(ForumComment).filter(
            ForumComment.user_id == user_id
        )
        
        if search:
            search_pattern = f"%{search}%"
            query = query.filter(ForumComment.content.like(search_pattern))

        total = query.count()
        comments = query.order_by(desc(ForumComment.created_at)).offset((page - 1) * page_size).limit(page_size).all()

        return comments, total

    @classmethod
    def reorder_content_blocks(cls, db: Session, post_id: int, user_id: int, block_orders: List[dict]) -> Optional[ForumPost]:
        """重新排序内容块
        
        Args:
            block_orders: 包含id和order的字典列表，例如：[{"id": 0, "order": 1}, {"id": 1, "order": 0}]
        """
        post = db.query(ForumPost).filter(
            ForumPost.id == post_id,
            ForumPost.user_id == user_id
        ).first()

        if not post or not post.content_blocks:
            return None

        try:
            # 解析现有内容块
            blocks = json.loads(post.content_blocks)
            
            # 创建order映射
            order_map = {item['id']: item['order'] for item in block_orders}
            
            # 更新每个块的order
            for i, block in enumerate(blocks):
                if i in order_map:
                    block['order'] = order_map[i]
            
            # 按新order排序
            sorted_blocks = sorted(blocks, key=lambda x: x.get('order', 0))
            
            # 保存回数据库
            post.content_blocks = json.dumps(sorted_blocks)
            db.commit()
            db.refresh(post)
            return post
        except Exception as e:
            print(f"重新排序内容块失败: {e}")
            return None

    @classmethod
    def calculate_hot_score(cls, like_count: int, view_count: int, comment_count: int) -> float:
        """
        计算文章热度分数
        - 点赞权重: 50%
        - 浏览量权重: 40%
        - 评论权重: 10%
        使用对数加权算法
        """
        like_score = math.log10(like_count + 1) * 50
        view_score = math.log10(view_count + 1) * 40
        comment_score = math.log10(comment_count + 1) * 10
        
        return round(like_score + view_score + comment_score, 2)

    @classmethod
    def get_recommended_posts(cls, db: Session, limit: int = 5) -> List[dict]:
        """
        获取推荐文章列表
        基于热度算法推荐文章
        """
        # 获取所有帖子
        posts = db.query(ForumPost).all()
        
        # 计算每篇文章的热度分数
        post_scores = []
        for post in posts:
            score = cls.calculate_hot_score(
                like_count=post.like_count or 0,
                view_count=post.view_count or 0,
                comment_count=post.reply_count or 0
            )
            post_scores.append({
                'post': post,
                'score': score
            })
        
        # 按热度分数降序排序
        post_scores.sort(key=lambda x: x['score'], reverse=True)
        
        # 取前limit篇
        recommended = post_scores[:limit]
        
        # 构建返回数据
        result = []
        for item in recommended:
            post = item['post']
            # 获取作者信息
            from app.models.user import User
            author = db.query(User).filter(User.id == post.user_id).first()
            
            # 获取封面图片（优先使用content_blocks中的第一张图片，否则使用images中的第一张）
            cover_image = None
            if post.content_blocks:
                try:
                    blocks = json.loads(post.content_blocks)
                    for block in blocks:
                        if block.get('type') == 'image':
                            cover_image = block.get('content')
                            break
                except:
                    pass
            
            if not cover_image and post.images:
                try:
                    images = json.loads(post.images)
                    if images and len(images) > 0:
                        cover_image = images[0]
                except:
                    pass
            
            result.append({
                'id': post.id,
                'title': post.title,
                'cover_image': cover_image,
                'author_id': post.user_id,
                'author_name': author.name if author else post.user_id,
                'author_avatar': author.avatar if author else None,
                'like_count': post.like_count or 0,
                'comment_count': post.reply_count or 0,
                'view_count': post.view_count or 0,
                'hot_score': item['score'],
                'created_at': post.created_at
            })
        
        return result
