"""
Core graph algorithms for recipe navigation.

This module implements various algorithms for finding and recommending recipes:
- Graph Search (BFS/DFS)
- Backtracking
- Greedy algorithms
"""

from collections import deque
from typing import List, Tuple, Set, Optional, Dict, Any


class GraphSearchAlgorithms:
    """Implements graph search algorithms for recipe navigation."""
    
    def __init__(self, recipe_graph):
        self.graph = recipe_graph
    
    def breadth_first_search(self, start_recipe: str, target_criteria: Dict[str, Any]) -> List[str]:
        """
        BFS to find recipes matching target criteria.
        
        Args:
            start_recipe: Starting recipe ID
            target_criteria: Dictionary with criteria like {'cuisine': 'italian', 'difficulty': 'easy'}
        
        Returns:
            List of recipe IDs that match the criteria
        """
        if start_recipe not in self.graph.graph:
            return []
        
        visited = set()
        queue = deque([start_recipe])
        results = []
        
        while queue:
            current_recipe = queue.popleft()
            
            if current_recipe in visited:
                continue
            
            visited.add(current_recipe)
            
            # Check if current recipe matches criteria
            if self._matches_criteria(current_recipe, target_criteria):
                results.append(current_recipe)
            
            # Add neighbors to queue
            for neighbor, _ in self.graph.get_neighbors(current_recipe):
                if neighbor not in visited:
                    queue.append(neighbor)
        
        return results
    
    def depth_first_search(self, start_recipe: str, target_criteria: Dict[str, Any], 
                          max_depth: int = 3) -> List[str]:
        """
        DFS to find recipes matching target criteria.
        
        Args:
            start_recipe: Starting recipe ID
            target_criteria: Dictionary with criteria
            max_depth: Maximum search depth
        
        Returns:
            List of recipe IDs that match the criteria
        """
        if start_recipe not in self.graph.graph:
            return []
        
        visited = set()
        results = []
        
        def dfs_helper(recipe: str, depth: int):
            if depth > max_depth or recipe in visited:
                return
            
            visited.add(recipe)
            
            if self._matches_criteria(recipe, target_criteria):
                results.append(recipe)
            
            for neighbor, _ in self.graph.get_neighbors(recipe):
                dfs_helper(neighbor, depth + 1)
        
        dfs_helper(start_recipe, 0)
        return results
    
    def _matches_criteria(self, recipe_id: str, criteria: Dict[str, Any]) -> bool:
        """Check if a recipe matches the given criteria."""
        recipe = self.graph.get_recipe_info(recipe_id)
        
        for key, value in criteria.items():
            if key not in recipe or recipe[key] != value:
                return False
        
        return True


class BacktrackingAlgorithms:
    """Implements backtracking algorithms for recipe recommendation."""
    
    def __init__(self, recipe_graph):
        self.graph = recipe_graph
    
    def find_recipe_path(self, start_recipe: str, end_recipe: str, 
                        max_length: int = 5) -> Optional[List[str]]:
        """
        Find a path between two recipes using backtracking.
        
        Args:
            start_recipe: Starting recipe ID
            end_recipe: Target recipe ID
            max_length: Maximum path length
        
        Returns:
            List representing the path, or None if no path found
        """
        if start_recipe not in self.graph.graph or end_recipe not in self.graph.graph:
            return None
        
        def backtrack(current: str, target: str, path: List[str], visited: Set[str]) -> bool:
            if current == target:
                return True
            
            if len(path) >= max_length:
                return False
            
            for neighbor, _ in self.graph.get_neighbors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    path.append(neighbor)
                    
                    if backtrack(neighbor, target, path, visited):
                        return True
                    
                    # Backtrack
                    path.pop()
                    visited.remove(neighbor)
            
            return False
        
        path = [start_recipe]
        visited = {start_recipe}
        
        if backtrack(start_recipe, end_recipe, path, visited):
            return path
        
        return None
    
    def find_optimal_meal_plan(self, preferences: Dict[str, Any], 
                              num_meals: int = 3) -> List[str]:
        """
        Find an optimal combination of recipes for a meal plan using backtracking.
        
        Args:
            preferences: User preferences
            num_meals: Number of meals to plan
        
        Returns:
            List of recipe IDs for the meal plan
        """
        all_recipes = self.graph.get_all_recipes()
        best_plan = []
        best_score = 0
        
        def backtrack(current_plan: List[str], remaining_meals: int):
            nonlocal best_plan, best_score
            
            if remaining_meals == 0:
                score = self._calculate_plan_score(current_plan, preferences)
                if score > best_score:
                    best_score = score
                    best_plan = current_plan.copy()
                return
            
            for recipe in all_recipes:
                if recipe not in current_plan:
                    current_plan.append(recipe)
                    backtrack(current_plan, remaining_meals - 1)
                    current_plan.pop()
        
        backtrack([], num_meals)
        return best_plan
    
    def _calculate_plan_score(self, plan: List[str], preferences: Dict[str, Any]) -> float:
        """Calculate a score for a meal plan based on preferences."""
        score = 0
        
        for recipe_id in plan:
            recipe = self.graph.get_recipe_info(recipe_id)
            
            # Score based on preferences
            for key, preferred_value in preferences.items():
                if key in recipe and recipe[key] == preferred_value:
                    score += 1
            
            # Bonus for variety in cuisines
            cuisines = [self.graph.get_recipe_info(r)["cuisine"] for r in plan]
            unique_cuisines = len(set(cuisines))
            score += unique_cuisines * 0.5
        
        return score


class GreedyAlgorithms:
    """Implements greedy algorithms for recipe recommendation."""
    
    def __init__(self, recipe_graph):
        self.graph = recipe_graph
    
    def greedy_recommendation(self, start_recipe: str, 
                            preferences: Dict[str, Any], 
                            num_recommendations: int = 3) -> List[str]:
        """
        Generate recommendations using a greedy approach.
        
        Args:
            start_recipe: Starting recipe ID
            preferences: User preferences
            num_recommendations: Number of recommendations to generate
        
        Returns:
            List of recommended recipe IDs
        """
        if start_recipe not in self.graph.graph:
            return []
        
        visited = {start_recipe}
        recommendations = []
        current_candidates = [(start_recipe, 1.0)]  # (recipe_id, score)
        
        while len(recommendations) < num_recommendations and current_candidates:
            # Sort candidates by score (greedy choice)
            current_candidates.sort(key=lambda x: x[1], reverse=True)
            
            next_candidates = []
            
            for recipe_id, _ in current_candidates:
                if len(recommendations) >= num_recommendations:
                    break
                
                # Get neighbors and score them
                for neighbor, similarity in self.graph.get_neighbors(recipe_id):
                    if neighbor not in visited:
                        score = self._calculate_greedy_score(neighbor, preferences, similarity)
                        next_candidates.append((neighbor, score))
                        visited.add(neighbor)
                        
                        # Greedy choice: add the best candidate immediately
                        if not recommendations or score > 0.5:
                            recommendations.append(neighbor)
                            break
            
            current_candidates = next_candidates
        
        return recommendations[:num_recommendations]
    
    def greedy_ingredient_optimization(self, available_ingredients: List[str]) -> str:
        """
        Find the best recipe that can be made with available ingredients using greedy approach.
        
        Args:
            available_ingredients: List of available ingredients
        
        Returns:
            Recipe ID of the best match
        """
        available_set = set(available_ingredients)
        best_recipe = None
        best_score = 0
        
        for recipe_id in self.graph.get_all_recipes():
            recipe = self.graph.get_recipe_info(recipe_id)
            recipe_ingredients = set(recipe["ingredients"])
            
            # Greedy score: maximize ingredient overlap
            overlap = len(available_set.intersection(recipe_ingredients))
            total_needed = len(recipe_ingredients)
            
            if total_needed > 0:
                score = overlap / total_needed
                
                # Greedy choice: prioritize recipes we can make completely
                if overlap == total_needed:
                    score += 1.0
                
                if score > best_score:
                    best_score = score
                    best_recipe = recipe_id
        
        return best_recipe or ""
    
    def _calculate_greedy_score(self, recipe_id: str, preferences: Dict[str, Any], 
                               similarity: float) -> float:
        """Calculate a greedy score for a recipe based on preferences and similarity."""
        recipe = self.graph.get_recipe_info(recipe_id)
        score = similarity
        
        # Add preference bonuses
        for key, preferred_value in preferences.items():
            if key in recipe and recipe[key] == preferred_value:
                score += 0.3
        
        # Penalize high difficulty if not preferred
        if recipe.get("difficulty") == "hard" and preferences.get("difficulty") != "hard":
            score -= 0.2
        
        return max(0, score)