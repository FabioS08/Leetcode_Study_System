class Solution(object):

    def lengthOfLongestSubstring(self, s):

        """
        :type s: str
        :rtype: int
        """

        # Keep track of the maximum subsequence length present in the string
        max = 0

        if len(s) == 1: 
            return 1

        for i in range(len(s) - 1):

            current = '' + s[i]
            counter = 1

            for j in range(i + 1, len(s)):

                if s[j] not in current:

                    current += s[j]
                    counter += 1
                
                else: 
                    break

        return max
    
# The code above has a complexity of O(N^3) in the worst case, a sliding-window approach would be the optimal choice for this problem:

def lengthOfLongestSubstring(self, s):

        """
        :type s: str
        :rtype: int
        """

        # Implement a sliding-window approach where we keep track of:
        #
        #   - A dictionary storing the value and the last index where we saw it
        #   - The maximum length reached
        #   - The starting point of the sliding window

        if len(s) == 1:
            return 1

        lastSeen = {}
        maxLen = 0
        left = 0

        for right, char in enumerate(s):

            if char in lastSeen:
                left = max(left, lastSeen[char] + 1)

            lastSeen[char] = right
            maxLen = max(maxLen, right - left + 1)

        return maxLen