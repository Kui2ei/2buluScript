import json
from bs4 import BeautifulSoup

def extract_track_info(html_content):
    """
    Parses and extracts track information from the given HTML content.

    Args:
        html_content (str): A string containing the HTML of the track details page.

    Returns:
        dict: A dictionary containing all the extracted information.
    """
    # Initialize the BeautifulSoup object with the 'lxml' parser
    soup = BeautifulSoup(html_content, 'lxml')
    
    # Create an empty dictionary to store the extracted data
    track_data = {}

    # --- Start Data Extraction ---
    # Using try-except blocks to prevent the script from crashing if an element is not found

    # 1. Extract Track Name
    try:
        track_data['track_name'] = soup.select_one('.track-name').text.strip()
    except AttributeError:
        track_data['track_name'] = 'Not Found'

    # 2. Extract Track Number
    try:
        track_number_text = soup.select_one('.track-number').text
        track_data['track_number'] = track_number_text.replace('轨迹编号：', '').strip()
    except AttributeError:
        track_data['track_number'] = 'Not Found'

    # 3. Extract Author Information
    try:
        track_data['author_info'] = soup.select_one('.user_show ul li').text.strip()
    except AttributeError:
        track_data['author_info'] = 'Not Found'

    # 4. Extract Total Distance
    try:
        total_distance_p = soup.select_one('.jiben .big')
        # CORRECTED LINE: Changed 'text=True' to 'string=True'
        distance_value = total_distance_p.find(string=True, recursive=False).strip()
        distance_unit = total_distance_p.find('span').text.strip()
        track_data['total_distance'] = f"{distance_value} {distance_unit}"
    except AttributeError:
        track_data['total_distance'] = 'Not Found'

    # 5. Extract Time, Speed, Altitude, and Ascent
    try:
        guiji_items = soup.select('.guiji_num li')

        # Time Spent (运动耗时)
        time_item = guiji_items[0]
        time_value_part1 = time_item.contents[0].strip()
        time_value_part2 = time_item.find('span').text.strip()
        track_data['time_spent'] = time_value_part1 + time_value_part2

        # Average Speed (运动均速)
        speed_item = guiji_items[1]
        # CORRECTED LINE: Changed 'text=True' to 'string=True'
        speed_value = speed_item.find(string=True, recursive=False).strip()
        speed_unit = speed_item.find('span').text.strip()
        track_data['average_speed'] = f"{speed_value} {speed_unit}"

        # Highest Altitude (最高海拔)
        altitude_item = guiji_items[2]
        # CORRECTED LINE: Changed 'text=True' to 'string=True'
        altitude_value = altitude_item.find(string=True, recursive=False).strip()
        altitude_unit = altitude_item.find('span').text.strip()
        track_data['highest_altitude'] = f"{altitude_value} {altitude_unit}"

        # Cumulative Ascent (累计爬升)
        ascent_item = guiji_items[3]
        # CORRECTED LINE: Changed 'text=True' to 'string=True'
        ascent_value = ascent_item.find(string=True, recursive=False).strip()
        ascent_unit = ascent_item.find('span').text.strip()
        track_data['cumulative_ascent'] = f"{ascent_value} {ascent_unit}"

    except (AttributeError, IndexError):
        # Fill with default values if any of the above extractions fail
        track_data.setdefault('time_spent', 'Not Found')
        track_data.setdefault('average_speed', 'Not Found')
        track_data.setdefault('highest_altitude', 'Not Found')
        track_data.setdefault('cumulative_ascent', 'Not Found')

    return track_data


# --- Main execution block ---
if __name__ == "__main__":
    # **********************************************************
    # * Please replace 'your_file.html' with your actual HTML file name or path *
    # **********************************************************
    file_path = '1.html' 

    try:
        # Safely open and read the file using 'with' statement and 'utf-8' encoding
        with open(file_path, 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        # Call the function to extract information
        extracted_data = extract_track_info(html_content)
        
        # Pretty-print the result using json.dumps for better readability
        # ensure_ascii=False ensures that Chinese characters are displayed correctly
        print(json.dumps(extracted_data, indent=4, ensure_ascii=False))

    except FileNotFoundError:
        print(f"Error: The file '{file_path}' was not found. Please ensure the file name is correct and it is in the same directory as the script, or provide the full path.")
    except Exception as e:
        print(f"An unexpected error occurred while processing the file: {e}")
