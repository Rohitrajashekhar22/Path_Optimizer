from langchain.tools import BaseTool
from utils import optimize_route, calculate_total_distance
from llm import llm

class RouteOptimizerTool(BaseTool):
    name: str = "RouteOptimizerTool"
    description: str = "Optimizes the route for a list of locations by finding the shortest path. Input should be a comma-separated list of location names."

    def _run(self, locations: str) -> str:
        """
        Run the route optimization tool.
        Input: comma-separated list of locations
        Output: optimized path and total distance
        """
        try:
            # Parse locations
            loc_list = [loc.strip() for loc in locations.split(',') if loc.strip()]

            if len(loc_list) < 2:
                return "Error: At least 2 locations are required."

            # Get coordinates for ALL locations from LLM
            loc_coord_pairs = []
            for loc in loc_list:
                try:
                    prompt = f"What are the decimal latitude and longitude coordinates of {loc}? Respond with ONLY two numbers separated by a comma, like: 19.0760,72.8777"
                    response = llm.invoke(prompt)
                    content = response.content.strip()
                    
                    # Try to extract coordinates from the response
                    # Look for patterns like "19.0760,72.8777" or "19.0760, 72.8777"
                    import re
                    coord_match = re.search(r'(-?\d+\.?\d*)\s*,\s*(-?\d+\.?\d*)', content)
                    if coord_match:
                        lat, lon = float(coord_match.group(1)), float(coord_match.group(2))
                        # Validate ranges
                        if -90 <= lat <= 90 and -180 <= lon <= 180:
                            loc_coord_pairs.append((loc, (lat, lon)))
                        else:
                            return f"Error: Invalid coordinate ranges for {loc}. Got: {lat},{lon}"
                    else:
                        return f"Error: Could not parse coordinates for {loc}. Response: '{content}'"
                except Exception as e:
                    return f"Error getting coordinates for {loc}: {str(e)}"

            # Extract coordinates for optimization
            coords = [pair[1] for pair in loc_coord_pairs]

            # Optimize route
            optimal_coords, total_dist = optimize_route(coords)

            # Map back to location names in optimized order
            # Since optimize_route reorders coords, we need to find which original location matches each optimal coord
            optimal_locs = []
            for opt_coord in optimal_coords:
                for loc, coord in loc_coord_pairs:
                    if coord == opt_coord:
                        optimal_locs.append(loc)
                        break

            path_str = " -> ".join(optimal_locs)
            estimated_time_hours = total_dist / 80  # Assume 80 km/h average speed
            estimated_time = f"{estimated_time_hours:.1f} hours"

            result = f"Optimized Path: {path_str}\nTotal Distance: {total_dist:.2f} km\nEstimated Time: {estimated_time}"
            return result

        except Exception as e:
            return f"Error in route optimization: {str(e)}"

    async def _arun(self, locations: str) -> str:
        """Async version of _run"""
        return self._run(locations)