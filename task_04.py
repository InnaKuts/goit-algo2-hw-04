from trie import Trie

class Homework(Trie):
    def __init__(self):
        super().__init__()
        # Reverse trie for efficient suffix search
        self._reverse_trie = Trie()
    
    def put(self, key, value=None):
        # Add to normal trie
        super().put(key, value)
        # Add reversed word to reverse trie for suffix search
        if isinstance(key, str) and key:
            reversed_key = key[::-1]
            self._reverse_trie.put(reversed_key, value)
    
    def delete(self, key):
        # Delete from normal trie
        result = super().delete(key)
        # Delete from reverse trie
        if isinstance(key, str) and key:
            reversed_key = key[::-1]
            self._reverse_trie.delete(reversed_key)
        return result
    
    def count_words_with_suffix(self, pattern) -> int:
        if not isinstance(pattern, str):
            raise TypeError(f"Illegal argument for count_words_with_suffix: pattern = {pattern} must be a string")
        
        if not pattern:
            raise ValueError("Pattern cannot be empty")
        
        # Reverse the pattern and search as prefix in reverse trie
        reversed_pattern = pattern[::-1]
        words_with_suffix = self._reverse_trie.keys_with_prefix(reversed_pattern)
        
        return len(words_with_suffix)

    def has_prefix(self, prefix) -> bool:
        if not isinstance(prefix, str):
            raise TypeError(f"Illegal argument for has_prefix: prefix = {prefix} must be a string")
        
        if not prefix:
            raise ValueError("Prefix cannot be empty")
        
        # Navigate to the prefix node
        current = self.root
        for char in prefix:
            if char not in current.children:
                return False
            current = current.children[char]
        
        # Check if there's at least one word starting from this node
        return self._has_word(current)
    
    def _has_word(self, node):
        # If this node is a complete word
        if node.value is not None:
            return True
        
        # Check children recursively
        for child in node.children.values():
            if self._has_word(child):
                return True
        
        return False

if __name__ == "__main__":
    trie = Homework()
    words = ["apple", "application", "banana", "cat"]
    for i, word in enumerate(words):
        trie.put(word, i)

    # Перевірка кількості слів, що закінчуються на заданий суфікс
    assert trie.count_words_with_suffix("e") == 1  # apple
    assert trie.count_words_with_suffix("ion") == 1  # application
    assert trie.count_words_with_suffix("a") == 1  # banana
    assert trie.count_words_with_suffix("at") == 1  # cat

    # Перевірка наявності префікса
    assert trie.has_prefix("app") == True  # apple, application
    assert trie.has_prefix("bat") == False
    assert trie.has_prefix("ban") == True  # banana
    assert trie.has_prefix("ca") == True  # cat
