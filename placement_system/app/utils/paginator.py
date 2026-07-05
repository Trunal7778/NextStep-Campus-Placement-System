"""
Pagination Utility
Provides consistent pagination across all list views
"""
from flask import request
from math import ceil


class Paginator:
    """Production-grade pagination helper"""
    
    def __init__(self, query, page=None, per_page=None):
        """
        Initialize paginator
        
        Args:
            query: SQLAlchemy query object
            page: Page number (default: from request args)
            per_page: Items per page (default: from config or 20)
        """
        self.query = query
        self.page = page or int(request.args.get('page', 1))
        
        from flask import current_app
        self.per_page = per_page or current_app.config.get('ITEMS_PER_PAGE', 20)
        
        # Ensure valid page number
        if self.page < 1:
            self.page = 1
        
        # Get total count
        self.total = query.count()
        self.pages = ceil(self.total / self.per_page) if self.total > 0 else 1
        
        # Ensure page doesn't exceed max
        if self.page > self.pages:
            self.page = self.pages
    
    @property
    def items(self):
        """Get items for current page"""
        offset = (self.page - 1) * self.per_page
        return self.query.limit(self.per_page).offset(offset).all()
    
    @property
    def has_prev(self):
        """Check if there's a previous page"""
        return self.page > 1
    
    @property
    def has_next(self):
        """Check if there's a next page"""
        return self.page < self.pages
    
    @property
    def prev_num(self):
        """Get previous page number"""
        return self.page - 1 if self.has_prev else None
    
    @property
    def next_num(self):
        """Get next page number"""
        return self.page + 1 if self.has_next else None
    
    def iter_pages(self, left_edge=2, left_current=2, right_current=3, right_edge=2):
        """
        Iterate over page numbers for pagination display
        
        Args:
            left_edge: Pages to show at left edge
            left_current: Pages to show left of current
            right_current: Pages to show right of current
            right_edge: Pages to show at right edge
        
        Yields:
            Page numbers (None for gaps)
        """
        last = 0
        for num in range(1, self.pages + 1):
            if (
                num <= left_edge
                or (num > self.page - left_current - 1 and num < self.page + right_current)
                or num > self.pages - right_edge
            ):
                if last + 1 != num:
                    yield None
                yield num
                last = num
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            'page': self.page,
            'per_page': self.per_page,
            'total': self.total,
            'pages': self.pages,
            'has_prev': self.has_prev,
            'has_next': self.has_next,
            'prev_num': self.prev_num,
            'next_num': self.next_num
        }
