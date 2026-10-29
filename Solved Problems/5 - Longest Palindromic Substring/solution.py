class Solution(object):

    def findSequence(self, s, length, j, k):

        '''
        :type s: str
        :type length: int [length of s]
        :type j: int [index left]
        :type k: int [index right]
        :rtype: str
        '''

        start, end = 0, 0

        while j >= 0 and k < length and s[j] == s[k]:

            start, end = j, k
            j -= 1
            k += 1

        return start, end


    def longestPalindrome(self, s):

        '''
        :type s: str
        :rtype: str
        '''
        
        start, end = 0, 0
        length = len(s)

        for i in range(length):

            # ODD
            a1, b1 = self.findSequence(s, length, i, i)

            # EVEN
            a2, b2 = self.findSequence(s, length, i, i + 1)

            l1 = (b1 - a1)
            l2 = (b2 - a2)
            l3 = (end - start)

            if l1 > l2 and l1 > l3:
                start, end = a1, b1
            
            elif l2 > l1 and l2 > l3:
                start, end = a2, b2

        return s[start:end + 1]