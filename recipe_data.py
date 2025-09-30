"""
Sample data and graph representation for the flavor graph system.

This module contains sample recipe data and functions to build
the graph representation of recipes and their relationships.
"""

# Sample recipe data
RECIPES = {
    "pasta_carbonara": {
        "name": "Pasta Carbonara",
        "ingredients": ["pasta", "eggs", "bacon", "parmesan", "black_pepper"],
        "cooking_time": 20,
        "difficulty": "medium",
        "cuisine": "italian"
    },
    "chicken_curry": {
        "name": "Chicken Curry",
        "ingredients": ["chicken", "onion", "garlic", "ginger", "curry_powder", "coconut_milk"],
        "cooking_time": 45,
        "difficulty": "medium",
        "cuisine": "indian"
    },
    "beef_stir_fry": {
        "name": "Beef Stir Fry",
        "ingredients": ["beef", "broccoli", "bell_pepper", "soy_sauce", "garlic", "ginger"],
        "cooking_time": 15,
        "difficulty": "easy",
        "cuisine": "asian"
    },
    "greek_salad": {
        "name": "Greek Salad",
        "ingredients": ["tomatoes", "cucumber", "olives", "feta_cheese", "olive_oil"],
        "cooking_time": 10,
        "difficulty": "easy",
        "cuisine": "greek"
    },
    "chocolate_cake": {
        "name": "Chocolate Cake",
        "ingredients": ["flour", "cocoa_powder", "sugar", "eggs", "butter", "milk"],
        "cooking_time": 60,
        "difficulty": "hard",
        "cuisine": "american"
    }
}

class RecipeGraph:
    """
    Represents recipes as a graph where nodes are recipes and edges represent similarity.
    """
    
    def __init__(self):
        self.recipes = RECIPES
        self.graph = {}
        self._build_graph()
    
    def _build_graph(self):
        """Build the graph representation based on recipe similarities."""
        for recipe_id in self.recipes:
            self.graph[recipe_id] = []
        
        # Calculate similarities and create edges
        recipe_ids = list(self.recipes.keys())
        for i, recipe1 in enumerate(recipe_ids):
            for recipe2 in recipe_ids[i+1:]:
                similarity = self._calculate_similarity(recipe1, recipe2)
                if similarity > 0.3:  # Threshold for creating an edge
                    self.graph[recipe1].append((recipe2, similarity))
                    self.graph[recipe2].append((recipe1, similarity))
    
    def _calculate_similarity(self, recipe1_id, recipe2_id):
        """Calculate similarity between two recipes based on shared ingredients."""
        recipe1 = self.recipes[recipe1_id]
        recipe2 = self.recipes[recipe2_id]
        
        ingredients1 = set(recipe1["ingredients"])
        ingredients2 = set(recipe2["ingredients"])
        
        if not ingredients1 or not ingredients2:
            return 0.0
        
        intersection = ingredients1.intersection(ingredients2)
        union = ingredients1.union(ingredients2)
        
        return len(intersection) / len(union)
    
    def get_neighbors(self, recipe_id):
        """Get neighboring recipes with their similarity scores."""
        return self.graph.get(recipe_id, [])
    
    def get_recipe_info(self, recipe_id):
        """Get detailed information about a recipe."""
        return self.recipes.get(recipe_id, {})
    
    def get_all_recipes(self):
        """Get all available recipe IDs."""
        return list(self.recipes.keys())