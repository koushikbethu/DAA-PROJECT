"""
Flask web application for the Flavor Graph system.

This module provides a web interface for recipe navigation using graph algorithms.
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for
import json
from typing import List, Dict, Any, Optional

try:
    from .recipe_data import RecipeGraph
    from .graph_algorithms import GraphSearchAlgorithms, BacktrackingAlgorithms, GreedyAlgorithms
except ImportError:
    from recipe_data import RecipeGraph
    from graph_algorithms import GraphSearchAlgorithms, BacktrackingAlgorithms, GreedyAlgorithms


app = Flask(__name__)
app.config['SECRET_KEY'] = 'flavor_graph_secret_key_2025'

# Initialize the flavor navigator components
recipe_graph = RecipeGraph()
graph_search = GraphSearchAlgorithms(recipe_graph)
backtracking = BacktrackingAlgorithms(recipe_graph)
greedy = GreedyAlgorithms(recipe_graph)


class FlavorNavigatorWeb:
    """Web version of the FlavorNavigator class."""
    
    def __init__(self):
        self.recipe_graph = recipe_graph
        self.graph_search = graph_search
        self.backtracking = backtracking
        self.greedy = greedy
    
    def get_recipe_recommendations(self, start_recipe: str, method: str = "greedy", 
                                 preferences: Optional[Dict[str, Any]] = None, 
                                 num_recommendations: int = 3) -> List[Dict[str, Any]]:
        """Get recipe recommendations using the specified method."""
        if preferences is None:
            preferences = {}
        
        recipe_id = self._get_recipe_id(start_recipe)
        if not recipe_id:
            return []
        
        if method.lower() == "greedy":
            recommendations = self.greedy.greedy_recommendation(
                recipe_id, preferences, num_recommendations
            )
        elif method.lower() == "bfs":
            recommendations = self.graph_search.breadth_first_search(
                recipe_id, preferences
            )[:num_recommendations]
        elif method.lower() == "dfs":
            recommendations = self.graph_search.depth_first_search(
                recipe_id, preferences
            )[:num_recommendations]
        elif method.lower() == "backtrack":
            all_recipes = self.recipe_graph.get_all_recipes()
            recommendations = []
            for target_recipe in all_recipes:
                if self._matches_preferences(target_recipe, preferences):
                    path = self.backtracking.find_recipe_path(recipe_id, target_recipe)
                    if path and len(path) > 1:
                        recommendations.extend(path[1:])
                        if len(recommendations) >= num_recommendations:
                            break
            recommendations = recommendations[:num_recommendations]
        else:
            return []
        
        return [self._get_recipe_details(rec_id) for rec_id in recommendations]
    
    def find_recipe_by_ingredients(self, available_ingredients: List[str]) -> Dict[str, Any]:
        """Find the best recipe that can be made with available ingredients."""
        recipe_id = self.greedy.greedy_ingredient_optimization(available_ingredients)
        return self._get_recipe_details(recipe_id) if recipe_id else {}
    
    def create_meal_plan(self, preferences: Dict[str, Any], num_meals: int = 3) -> List[Dict[str, Any]]:
        """Create an optimal meal plan using backtracking."""
        meal_plan = self.backtracking.find_optimal_meal_plan(preferences, num_meals)
        return [self._get_recipe_details(recipe_id) for recipe_id in meal_plan]
    
    def find_recipe_path(self, start_recipe: str, end_recipe: str) -> List[Dict[str, Any]]:
        """Find a path between two recipes."""
        start_id = self._get_recipe_id(start_recipe)
        end_id = self._get_recipe_id(end_recipe)
        
        if not start_id or not end_id:
            return []
        
        path = self.backtracking.find_recipe_path(start_id, end_id)
        return [self._get_recipe_details(recipe_id) for recipe_id in path] if path else []
    
    def get_all_recipes(self) -> List[Dict[str, Any]]:
        """Get information about all available recipes."""
        all_recipe_ids = self.recipe_graph.get_all_recipes()
        return [self._get_recipe_details(recipe_id) for recipe_id in all_recipe_ids]
    
    def get_recipe_details(self, recipe_identifier: str) -> Dict[str, Any]:
        """Get detailed information about a specific recipe."""
        recipe_id = self._get_recipe_id(recipe_identifier)
        return self._get_recipe_details(recipe_id) if recipe_id else {}
    
    def get_similar_recipes(self, recipe_identifier: str) -> List[Dict[str, Any]]:
        """Get recipes similar to the specified recipe."""
        recipe_id = self._get_recipe_id(recipe_identifier)
        if not recipe_id:
            return []
        
        neighbors = self.recipe_graph.get_neighbors(recipe_id)
        similar_recipes = []
        
        for neighbor_id, similarity in neighbors:
            recipe_details = self._get_recipe_details(neighbor_id)
            recipe_details["similarity_score"] = similarity
            similar_recipes.append(recipe_details)
        
        similar_recipes.sort(key=lambda x: x["similarity_score"], reverse=True)
        return similar_recipes
    
    def _get_recipe_id(self, recipe_identifier: str) -> Optional[str]:
        """Convert recipe name or ID to a valid recipe ID."""
        if recipe_identifier in self.recipe_graph.recipes:
            return recipe_identifier
        
        identifier_lower = recipe_identifier.lower()
        for recipe_id, recipe_data in self.recipe_graph.recipes.items():
            if recipe_data["name"].lower() == identifier_lower:
                return recipe_id
        
        return None
    
    def _get_recipe_details(self, recipe_id: str) -> Dict[str, Any]:
        """Get full recipe details including ID."""
        recipe_info = self.recipe_graph.get_recipe_info(recipe_id)
        if recipe_info:
            recipe_details = recipe_info.copy()
            recipe_details["id"] = recipe_id
            return recipe_details
        return {}
    
    def _matches_preferences(self, recipe_id: str, preferences: Dict[str, Any]) -> bool:
        """Check if a recipe matches user preferences."""
        recipe = self.recipe_graph.get_recipe_info(recipe_id)
        
        for key, value in preferences.items():
            if key not in recipe or recipe[key] != value:
                return False
        
        return True


# Initialize the navigator
navigator = FlavorNavigatorWeb()


@app.route('/')
def index():
    """Home page with all available options."""
    return render_template('index.html')


@app.route('/recommendations')
def recommendations_page():
    """Recipe recommendations page."""
    recipes = navigator.get_all_recipes()
    return render_template('recommendations.html', recipes=recipes)


@app.route('/api/recommendations', methods=['POST'])
def get_recommendations():
    """API endpoint for getting recipe recommendations."""
    data = request.get_json()
    
    start_recipe = data.get('start_recipe', '')
    method = data.get('method', 'greedy')
    preferences = data.get('preferences', {})
    num_recommendations = int(data.get('num_recommendations', 3))
    
    recommendations = navigator.get_recipe_recommendations(
        start_recipe, method, preferences, num_recommendations
    )
    
    return jsonify({
        'success': True,
        'recommendations': recommendations,
        'method': method
    })


@app.route('/ingredients')
def ingredients_page():
    """Ingredient-based recipe search page."""
    return render_template('ingredients.html')


@app.route('/api/ingredients', methods=['POST'])
def find_by_ingredients():
    """API endpoint for finding recipes by ingredients."""
    data = request.get_json()
    ingredients = data.get('ingredients', [])
    
    recipe = navigator.find_recipe_by_ingredients(ingredients)
    
    return jsonify({
        'success': True,
        'recipe': recipe
    })


@app.route('/meal-plan')
def meal_plan_page():
    """Meal plan creation page."""
    return render_template('meal_plan.html')


@app.route('/api/meal-plan', methods=['POST'])
def create_meal_plan():
    """API endpoint for creating meal plans."""
    data = request.get_json()
    
    preferences = data.get('preferences', {})
    num_meals = int(data.get('num_meals', 3))
    
    meal_plan = navigator.create_meal_plan(preferences, num_meals)
    
    return jsonify({
        'success': True,
        'meal_plan': meal_plan
    })


@app.route('/recipe-path')
def recipe_path_page():
    """Recipe path finding page."""
    recipes = navigator.get_all_recipes()
    return render_template('recipe_path.html', recipes=recipes)


@app.route('/api/recipe-path', methods=['POST'])
def find_recipe_path():
    """API endpoint for finding paths between recipes."""
    data = request.get_json()
    
    start_recipe = data.get('start_recipe', '')
    end_recipe = data.get('end_recipe', '')
    
    path = navigator.find_recipe_path(start_recipe, end_recipe)
    
    return jsonify({
        'success': True,
        'path': path
    })


@app.route('/all-recipes')
def all_recipes_page():
    """View all recipes page."""
    recipes = navigator.get_all_recipes()
    return render_template('all_recipes.html', recipes=recipes)


@app.route('/recipe-details/<recipe_id>')
def recipe_details_page(recipe_id):
    """Recipe details page."""
    recipe = navigator.get_recipe_details(recipe_id)
    similar_recipes = navigator.get_similar_recipes(recipe_id)
    
    return render_template('recipe_details.html', recipe=recipe, similar_recipes=similar_recipes)


@app.route('/api/recipe-details/<recipe_id>')
def get_recipe_details_api(recipe_id):
    """API endpoint for getting recipe details."""
    recipe = navigator.get_recipe_details(recipe_id)
    
    return jsonify({
        'success': True,
        'recipe': recipe
    })


@app.route('/similar-recipes')
def similar_recipes_page():
    """Similar recipes page."""
    recipes = navigator.get_all_recipes()
    return render_template('similar_recipes.html', recipes=recipes)


@app.route('/api/similar-recipes', methods=['POST'])
def find_similar_recipes():
    """API endpoint for finding similar recipes."""
    data = request.get_json()
    recipe_identifier = data.get('recipe_identifier', '')
    
    similar_recipes = navigator.get_similar_recipes(recipe_identifier)
    
    return jsonify({
        'success': True,
        'similar_recipes': similar_recipes
    })


@app.errorhandler(404)
def not_found(error):
    """404 error handler."""
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_error(error):
    """500 error handler."""
    return render_template('500.html'), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)