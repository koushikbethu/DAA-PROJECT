# Flavor Graph - Recipe Navigation System

A Python package that uses graph algorithms to navigate and recommend recipes based on ingredient similarity and user preferences.

## Features

- **Graph-based Recipe Representation**: Recipes are represented as nodes in a graph with edges indicating similarity
- **Multiple Algorithm Support**:
  - **Breadth-First Search (BFS)**: Find recipes matching criteria layer by layer
  - **Depth-First Search (DFS)**: Deep exploration of recipe connections
  - **Backtracking**: Find optimal meal plans and recipe paths
  - **Greedy Algorithms**: Quick recommendations based on local optimization
- **Interactive CLI**: User-friendly command-line interface
- **Flexible Preferences**: Support for cuisine, difficulty, and cooking time preferences
- **Ingredient-based Search**: Find recipes based on available ingredients

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd flavor_graph
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Command Line Interface

Run the main application:
```bash
python -m flavor_graph.navigator
```

### Programmatic Usage

```python
from flavor_graph.navigator import FlavorNavigator

# Initialize the navigator
navigator = FlavorNavigator()

# Get recipe recommendations
recommendations = navigator.get_recipe_recommendations(
    start_recipe="pasta_carbonara",
    method="greedy",
    preferences={"cuisine": "italian", "difficulty": "easy"},
    num_recommendations=3
)

# Find recipe by available ingredients
recipe = navigator.find_recipe_by_ingredients(
    ["chicken", "onion", "garlic", "ginger"]
)

# Create a meal plan
meal_plan = navigator.create_meal_plan(
    preferences={"difficulty": "easy"},
    num_meals=3
)

# Find similar recipes
similar = navigator.get_similar_recipes("chicken_curry")
```

## Algorithms

### Graph Search Algorithms
- **BFS**: Explores recipes in breadth-first manner, good for finding recipes at specific "distances"
- **DFS**: Deep exploration with depth limits, useful for finding diverse recommendations

### Backtracking Algorithms
- **Recipe Path Finding**: Find connections between any two recipes
- **Optimal Meal Planning**: Create balanced meal plans using constraint satisfaction

### Greedy Algorithms
- **Quick Recommendations**: Fast recommendations based on immediate best choices
- **Ingredient Optimization**: Find best recipes for available ingredients

## Recipe Data Structure

Each recipe contains:
- `name`: Display name
- `ingredients`: List of ingredient names
- `cooking_time`: Time in minutes
- `difficulty`: "easy", "medium", or "hard"
- `cuisine`: Cuisine type (e.g., "italian", "indian", "asian")

## Graph Construction

The recipe graph is built using ingredient similarity:
- **Nodes**: Individual recipes
- **Edges**: Weighted by Jaccard similarity of ingredients
- **Threshold**: Minimum similarity of 0.3 required for edge creation

## Similarity Calculation

Similarity between recipes is calculated using the Jaccard index:
```
similarity = |ingredients_A ∩ ingredients_B| / |ingredients_A ∪ ingredients_B|
```

## Example Recipes

The system includes sample recipes:
- Pasta Carbonara (Italian, Medium)
- Chicken Curry (Indian, Medium)
- Beef Stir Fry (Asian, Easy)
- Greek Salad (Greek, Easy)
- Chocolate Cake (American, Hard)

## API Reference

### FlavorNavigator Class

#### Methods

- `get_recipe_recommendations(start_recipe, method, preferences, num_recommendations)`: Get recipe recommendations
- `find_recipe_by_ingredients(available_ingredients)`: Find best recipe for given ingredients
- `create_meal_plan(preferences, num_meals)`: Create optimal meal plan
- `find_recipe_path(start_recipe, end_recipe)`: Find path between recipes
- `get_similar_recipes(recipe_identifier)`: Find similar recipes
- `get_recipe_details(recipe_identifier)`: Get detailed recipe information

#### Parameters

- `method`: Algorithm choice ("greedy", "bfs", "dfs", "backtrack")
- `preferences`: Dictionary with keys like "cuisine", "difficulty", "cooking_time"
- `num_recommendations`: Number of results to return

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-algorithm`)
3. Commit your changes (`git commit -am 'Add new algorithm'`)
4. Push to the branch (`git push origin feature/new-algorithm`)
5. Create a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Future Enhancements

- [ ] Machine learning-based similarity calculation
- [ ] Nutritional information integration
- [ ] Recipe rating and review system
- [ ] Web interface
- [ ] Database integration for larger recipe collections
- [ ] Advanced dietary restriction support
- [ ] Recipe scaling based on serving size